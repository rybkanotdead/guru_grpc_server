import uuid
import datetime
from typing import Iterator
from time import sleep

import grpc
from google.protobuf.timestamp_pb2 import Timestamp

from generated import image_service_pb2, image_service_pb2_grpc
from src.models import ImageModel, TimestampModel
from src.services.image_repository import ImageRepository


class ImageServiceImpl(image_service_pb2_grpc.ImageServiceServicer):
    """gRPC service implementation for image management"""

    def __init__(self, repository: ImageRepository):
        self._repo = repository

    def GetImage(
        self,
        request: image_service_pb2.ImageIdRequest,
        context: grpc.ServicerContext
    ) -> image_service_pb2.ImageData:
        """Retrieve single image by ID"""
        image = self._repo.find_by_id(request.image_id)

        if image is None:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Image '{request.image_id}' does not exist")
            return image_service_pb2.ImageData()

        return self._build_image_response(image)

    def UploadImage(
        self,
        request: image_service_pb2.ImageUploadRequest,
        context: grpc.ServicerContext
    ) -> image_service_pb2.ImageData:
        """Upload single image to repository"""
        new_id = str(uuid.uuid4())
        timestamp = self._create_timestamp()

        image_model = ImageModel(
            image_id=new_id,
            title=request.title,
            created_at=TimestampModel(
                seconds=timestamp.seconds,
                nanos=timestamp.nanos
            ),
            image_data=request.image_data
        )

        self._repo.save(image_model)
        return self._build_image_response(image_model)

    def BatchUploadImages(
        self,
        request_iterator: Iterator[image_service_pb2.ImageUploadRequest],
        context: grpc.ServicerContext
    ) -> image_service_pb2.BatchUploadResult:
        """Handle streaming batch upload of multiple images"""
        uploaded_ids = []
        failed_count = 0

        for image_request in request_iterator:
            try:
                new_id = str(uuid.uuid4())
                timestamp = self._create_timestamp()

                image_model = ImageModel(
                    image_id=new_id,
                    title=image_request.title,
                    created_at=TimestampModel(
                        seconds=timestamp.seconds,
                        nanos=timestamp.nanos
                    ),
                    image_data=image_request.image_data
                )

                self._repo.save(image_model)
                uploaded_ids.append(new_id)

            except Exception as error:
                failed_count += 1
                print(f"Failed to upload image: {error}")

        total_count = len(uploaded_ids) + failed_count
        success = len(uploaded_ids) > 0

        message = (
            f"Uploaded {len(uploaded_ids)}/{total_count} images successfully"
            if failed_count > 0
            else f"All {len(uploaded_ids)} images uploaded successfully"
        )

        return image_service_pb2.BatchUploadResult(
            is_successful=success,
            status_message=message,
            image_ids=uploaded_ids
        )

    def GetRandomImages(
        self,
        request: image_service_pb2.RandomImagesRequest,
        context: grpc.ServicerContext
    ) -> Iterator[image_service_pb2.ImageData]:
        """Stream random images to client"""
        for image in self._repo.get_random_images(request.limit):
            sleep(0.5)  # Simulate processing delay
            yield self._build_image_response(image)

    @staticmethod
    def _create_timestamp() -> Timestamp:
        """Create current timestamp in protobuf format"""
        ts = Timestamp()
        ts.FromDatetime(datetime.datetime.now(datetime.timezone.utc))
        return ts

    @staticmethod
    def _build_image_response(image: ImageModel) -> image_service_pb2.ImageData:
        """Convert internal model to protobuf response"""
        return image_service_pb2.ImageData(
            image_id=image.image_id,
            title=image.title,
            timestamp=Timestamp(
                seconds=image.created_at.seconds,
                nanos=image.created_at.nanos
            ),
            image_data=image.image_data
        )
