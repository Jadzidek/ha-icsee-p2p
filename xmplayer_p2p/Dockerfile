FROM ghcr.io/home-assistant/base:latest
WORKDIR /app
RUN apk add --no-cache python3 py3-pip ffmpeg git \
    && git init /tmp/icsee-upstream \
    && git -C /tmp/icsee-upstream remote add origin https://github.com/ddev-io/icsee-p2p-camera-client.git \
    && git -C /tmp/icsee-upstream fetch --depth 1 origin 94118221ea35a60f849639d3e156d80df089f4d1 \
    && git -C /tmp/icsee-upstream checkout --detach FETCH_HEAD \
    && cp -a /tmp/icsee-upstream/xmplayer /app/xmplayer \
    && rm -rf /tmp/icsee-upstream \
    && apk del git
COPY rootfs/app/ /app/
COPY run.sh /app/run.sh
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r /app/requirements.txt \
    && chmod a+x /app/run.sh
ENV PATH="/opt/venv/bin:$PATH"
CMD ["/app/run.sh"]
