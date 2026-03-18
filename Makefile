.PHONY: proto install run clean

# Generate Python code from proto files
proto:
	python -m grpc_tools.protoc \
		-I./protos \
		--python_out=./generated \
		--grpc_python_out=./generated \
		--pyi_out=./generated \
		./protos/image_service.proto

# Install dependencies
install:
	pip install -r requirements.txt

# Run the server
run:
	python main.py

# Clean generated files
clean:
	rm -rf generated/*
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Full setup: install deps and generate proto
setup: install proto
