FROM odoo:20.0

USER root

RUN pip install pglast --break-system-packages

USER odoo
