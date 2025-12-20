FROM python:3.11

WORKDIR /code

COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

RUN mkdir -p /code/cache
RUN chmod -R 777 /code/cache

COPY . .

EXPOSE 7860

CMD ["python", "app.py"]