FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    ODOO_HOME=/opt/odoo \
    VENV_PATH=/opt/venv

RUN apt-get update && apt-get install -y \
    build-essential \
    libxml2-dev \
    libxslt1-dev \
    libldap2-dev \
    libsasl2-dev \
    libjpeg-dev \
    libpq-dev \
    libffi-dev \
    libssl-dev \
    fontconfig \
    xfonts-75dpi \
    xfonts-base \
    libxrender1 \
    wget \
    bash \
    && rm -rf /var/lib/apt/lists/*

RUN wget -q https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-3/wkhtmltox_0.12.6.1-3.bookworm_arm64.deb \
    && apt-get update \
    && apt-get install -y ./wkhtmltox_0.12.6.1-3.bookworm_arm64.deb \
    && rm wkhtmltox_0.12.6.1-3.bookworm_arm64.deb \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv $VENV_PATH
ENV PATH="$VENV_PATH/bin:$PATH"

COPY ./odoo_github/requirements.txt /tmp/requirements.txt
RUN pip install --upgrade pip && pip install -r /tmp/requirements.txt
RUN pip install odoorpc pyjwt pydantic pypandoc odfpy python-docx "pypdf>=6.3.0" packaging
RUN pip install --upgrade setuptools

RUN apt-get update

RUN useradd -m odoo
USER odoo

WORKDIR $ODOO_HOME

CMD ["python", "odoo-bin", "-c", "/etc/odoo/odoo.conf"]
