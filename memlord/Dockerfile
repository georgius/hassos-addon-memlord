ARG BUILD_FROM=ghcr.io/myrikld/memlord:0.3.4
# hadolint ignore=DL3006
FROM ${BUILD_FROM}

ARG BUILD_ARCH
ARG BUILD_VERSION
ARG BUILD_DATE
ARG BUILD_DESCRIPTION
ARG BUILD_NAME
ARG BUILD_REF
ARG BUILD_REPOSITORY

RUN useradd --system --no-create-home memlord

COPY run.sh start.py ha_clients.py /
RUN chmod +x /run.sh

ENTRYPOINT []
CMD ["/run.sh"]

LABEL io.hass.version="${BUILD_VERSION}" \
      io.hass.type="app" \
      io.hass.arch="${BUILD_ARCH}"
