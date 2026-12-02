# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
FROM python:3.12-slim
RUN pip install --no-cache-dir FMPy==0.3.26
WORKDIR /app
COPY tools/fmi_reference.py tools/lab_recording.py /app/
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python","/app/fmi_reference.py"]
