FROM python:3.14-slim

COPY . /app

WORKDIR /app

RUN pip3 install flask flask_sqlalchemy flask-login matplotlib

CMD [ "python3", "app.py" ]
