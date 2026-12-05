FROM archlinux:latest

RUN pacman -Syu --noconfirm && \
    pacman -S --noconfirm --needed \
        archiso \
        grub \
        freetype2 \
        dosfstools \
        mtools \
        squashfs-tools \
        libisoburn \
        rsync \
        openssl \
        python \
        python-pillow && \
    pacman -Scc --noconfirm

WORKDIR /workspace
ENTRYPOINT ["/bin/bash", "/workspace/scripts/build-iso.sh"]
