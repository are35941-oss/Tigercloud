FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    openssh-server \
    tmate \
    sudo \
    curl \
    wget \
    nano \
    git \
    htop \
    net-tools \
    iproute2 \
    python3 \
    python3-pip \
    ca-certificates \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Configure SSH & root access
RUN mkdir -p /var/run/sshd && \
    echo 'root:tigercloud' | chpasswd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config

CMD ["/bin/bash", "-c", "service ssh start && tail -f /dev/null"]
