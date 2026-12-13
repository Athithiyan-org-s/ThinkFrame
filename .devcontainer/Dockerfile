FROM python:3.13-slim-bookworm
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       bash ca-certificates cmake curl g++ git make pkg-config protobuf-compiler xz-utils \
    && rm -rf /var/lib/apt/lists/*
