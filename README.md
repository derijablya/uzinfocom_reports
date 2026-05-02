# Uzinfocom Reports

## how to run

```bash
# create .env file
cp .env.example .env

# run docker compose
sudo docker compose up -d

# create superuser
sudo docker compose exec -it uzinfocom_reports_app python manage.py createsuperuser
```
go to http://127.0.0.1:8029/uzinfocom_reports/admin/ and authenticate using credentials for superuser you created in previous step. 


## GitHub metatadata import
```
sudo docker compose exec -it uzinfocom_reports_app python manage.py import_repos part1_1.json --batch_size=10000 
```

## Fetch top languages by repositories
```
curl --location 'localhost:8029/api/repositories/statistics/?year=2025'
```

## Fetch top languages by total byte size
```
curl --location 'localhost:8029/api/repositories/statistics/?year=2025&sort_by=total_size'
```