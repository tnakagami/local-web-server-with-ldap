# Setup django
## Preparations
### Execute makemigrations and migrate
Migrations are how Django stores changes to your models and Django manages your database schema automatically by using results of migration. To do this, from the command line, run the following command.

Please remember the two-step guides to making model changes:

1. Change your models (in `models.py`).
1. Run the following command to create migrations for those changes in your application and to apply those changes to the database.

    ```bash
    # In the host environment
    docker compose exec django bash
    # In the docker environment
    python manage.py makemigrations
    python manage.py migrate
    ```

### Create superuser account
In the host environemnt, you enter the following command then, the system creates superuser to database.

```bash
docker compose run --rm --no-deps -e DJANGO_EXECUTABLE_TYPE=development -e DJANGO_SUPERUSER_USERNAME='superuser-name' -e DJANGO_SUPERUSER_PASSWORD='StrongPasswordHere' -e DJANGO_SUPERUSER_EMAIL='admin@example.local' django python manage.py createsuperuser --noinput
```

### Collect static files
If you need static files such as admin site, then execute the following command.

```bash
# In the host environment
docker compose exec -u root django bash
# In the docker environment
chown -R user:user /var/static
exit # or press Ctrl + D

# In the host environment
docker compose exec django bash
# In the docker environment
python manage.py collectstatic --noinput
```

### Create multilingual localization messsages
Run the following commands to reflect translation messages.

```bash
#
# If you need to create/update translated file, type the following commands and execute them.
# In the docker environment
django-admin makemessages -l ${DJANGO_LANGUAGE_CODE:-en}
exit # or press Ctrl + D
#
# Edit .po files using your favorite editor (e.g. vim)
#
# In the host environment
docker compose run --rm django bash
#

# In the docker environment
django-admin compilemessages
```

Finally, execute the following command to exit the docker environment.

```bash
exit # or press Ctrl + D
```