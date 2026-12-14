FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Джерело yarn з простроченим ключем валить apt-get update у фічі docker-in-docker.
RUN rm -f /etc/apt/sources.list.d/yarn*
