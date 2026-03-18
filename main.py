"""
gRPC Image Service Server
Provides image upload, retrieval and streaming functionality
"""
import sys
import signal
from concurrent.futures import ThreadPoolExecutor

import grpc
from grpc_reflection.v1alpha import reflection

from generated import image_service_pb2, image_service_pb2_grpc
from src.services import InMemoryImageRepository, ImageServiceImpl


class ServerConfig:
    """Server configuration constants"""
    HOST = "[::]"
    PORT = 50051
    MAX_WORKERS = 10
    GRACE_PERIOD = 5


def create_server() -> grpc.Server:
    """Initialize and configure gRPC server"""
    server = grpc.server(
        ThreadPoolExecutor(max_workers=ServerConfig.MAX_WORKERS)
    )

    # Initialize repository and service
    image_repo = InMemoryImageRepository()
    image_service = ImageServiceImpl(image_repo)

    # Register service
    image_service_pb2_grpc.add_ImageServiceServicer_to_server(
        image_service, server
    )

    # Enable server reflection for debugging tools
    service_names = (
        image_service_pb2.DESCRIPTOR.services_by_name["ImageService"].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(service_names, server)

    # Bind server to port
    server.add_insecure_port(f"{ServerConfig.HOST}:{ServerConfig.PORT}")

    return server


def run_server():
    """Start gRPC server and handle shutdown"""
    server = create_server()
    server.start()

    print(f"🚀 Image gRPC Server running on port {ServerConfig.PORT}")
    print("Press Ctrl+C to stop...")

    def handle_shutdown(signum, frame):
        print("\n⏳ Shutting down server...")
        server.stop(ServerConfig.GRACE_PERIOD)
        print("✅ Server stopped gracefully")
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    server.wait_for_termination()


if __name__ == "__main__":
    run_server()
