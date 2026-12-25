# Local web server with LDAP

This app define other web server link on own lan.

## References
This app has relationsihp for `asset with ldap` which is one of my web apps.

Please check details to [asset-with-ldap (github link)](https://github.com/tnakagami/asset-with-ldap) if needed.

## Prerequisite
I assume that host environment is satisfied with the following conditions.

| Name | Detail | Command |
| :--- | :--- | :--- |
| Device | Raspberry Pi 3 Model B Plus Rev 1.3 | `cat /proc/cpuinfo \| sed -e "s/\s\s*/ /g" \| grep -oPi "(?<=model)(.*)" \| tr -d ':'` |
| Architecture | aarch64 (64-bit)	 | `uname -m` |
| OS | Debian GNU/Linux 13 (trixie) | `cat /etc/os-release \| grep -oP '(?<=PRETTY_NAME=")(.*)(?=")'` |

But because of using docker environment, you can use the other architecture such as amd64, arm64v8, i386 etc.

## Preparations
1. Install `git` and `docker` to your pc and enable each service.
2. Run the following command and change current directory to this project.

    ```bash
    git clone https://github.com/tnakagami/local-web-server-with-ldap.git
    ```

3. Create `.env` files by following markdown files.

    | Target | Path | Detail |
    | :--- | :--- | :--- |
    | postgres (db) | `./env_files/postgres/.env` | [`README.md`](./env_files/postgres/README.md) |
    | django (web) | `./env_files/django/.env` | [`README.md`](./env_files/django/README.md) |

4. Create `.env` file in the top directory of current project. The `.env` file consists of one environment variable.

    | Environment variable | Example | Enables (option) |
    | :--- | :--- | :--- |
    | `LOCAL_SERVER_TZ` | UTC | UTC, Asia/Tokyo, etc. |

    Please see [`env.sample`](./env.sample) for details.

5. Run the following command to create docker images.

    ```bash
    ./wrapper.sh build
    ```

6. Check [README.md](./django/README.md) to initialize django application.
