FROM rust@sha256:0372c87d4372dc1ae23caaf287f643f7c5ca799b40405efbb1bdf67588cc2629

RUN sed -i 's|http://security.debian.org/debian-security|http://deb.debian.org/debian-security|' /etc/apt/sources.list \
 && apt-get update -o Acquire::Retries=5 && DEBIAN_FRONTEND=noninteractive apt-get install -y libudev-dev

WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY src ./src

ARG FLAG
ENV FLAG=$FLAG

RUN cargo build --release

COPY solfire.so ./

CMD [ "./target/release/solfire" ]


