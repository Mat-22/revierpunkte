FROM python:3.14-slim

COPY . /app

WORKDIR /app

RUN apt update
RUN apt install python3 python3-pip -y
RUN pip3 install flask flask_sqlalchemy flask-login

CMD [ "python3", "app.py" ]
