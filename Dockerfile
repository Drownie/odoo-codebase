FROM odoo:19.0

USER root

RUN pip install pglast --break-system-packages

USER odoo