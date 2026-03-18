from typing import Protocol, Optional, Iterator
from random import shuffle
from src.models import ImageModel


class ImageRepository(Protocol):
    """Abstract repository interface for image storage operations"""

    def save(self, image: ImageModel) -> ImageModel:
        """Save image and return saved model"""
        ...

    def find_by_id(self, image_id: str) -> Optional[ImageModel]:
        """Find image by ID, return None if not found"""
        ...

    def get_random_images(self, limit: int) -> Iterator[ImageModel]:
        """Get random images up to specified limit"""
        ...


class InMemoryImageRepository:
    """In-memory implementation of image repository"""

    def __init__(self):
        self._storage: dict[str, ImageModel] = {}

    def save(self, image: ImageModel) -> ImageModel:
        """Store image in memory dictionary"""
        self._storage[image.image_id] = image
        return image

    def find_by_id(self, image_id: str) -> Optional[ImageModel]:
        """Retrieve image by ID from memory storage"""
        return self._storage.get(image_id)

    def get_random_images(self, limit: int) -> Iterator[ImageModel]:
        """Yield random images from storage"""
        all_images = list(self._storage.values())

        if not all_images:
            return

        shuffle(all_images)
        actual_limit = min(limit, len(all_images))

        for idx in range(actual_limit):
            yield all_images[idx]
