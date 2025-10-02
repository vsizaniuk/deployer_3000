FROM postgres:14

ENV DEBIAN_FRONTEND=noninteractive
ENV POSTGRES_PASSWORD=SinbadTS1815!

RUN apt-get update && \
    apt-get install -y git && \
    apt-get install -y pkg-config && \
    apt-get install -y make && \
    apt-get install -y gcc && \
    apt-get install -y postgresql-server-dev-14 && \
    apt-get install -y postgresql-14-repack && \
    apt-get install -y libdbi-perl libpg-perl && \
    apt-get install -y postgresql-plpython3-14

RUN git clone https://github.com/kumy/pg_amqp.git \
    && cd pg_amqp \
    && git checkout patch-1 \
    && make \
    && make install

RUN git clone https://github.com/MigOpsRepos/pg_dbms_job.git \
    && cd pg_dbms_job \
    && make \
    && make install
