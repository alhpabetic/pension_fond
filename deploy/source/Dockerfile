FROM python:3.8-alpine

RUN mkdir /app
WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --upgrade pip
RUN pip3 install -r requirements.txt
RUN apk update
RUN adduser -D ctf

COPY . .

RUN chmod +x app.py
RUN python3 init_db.py
RUN chown -R root:ctf .
RUN chmod 444 database.db

ENTRYPOINT ["python3", "./app.py"]