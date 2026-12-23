# Interactive Brokers Gateway Docker

[![Build](https://github.com/gnzsnz/ib-gateway-docker/actions/workflows/on-push-n-pr.yml/badge.svg?branch=master)](https://github.com/gnzsnz/ib-gateway-docker/actions) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT) [![GitHub Discussions](https://img.shields.io/github/discussions/gnzsnz/ib-gateway-docker)](https://github.com/gnzsnz/ib-gateway-docker/discussions) [![GitHub Repo stars](https://img.shields.io/github/stars/gnzsnz/ib-gateway-docker)](#repo-stats) [![GitHub forks](https://img.shields.io/github/forks/gnzsnz/ib-gateway-docker)](https://github.com/gnzsnz/ib-gateway-docker/network/members) [![GHCR pulls](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fgnzsnz%2Fib-gateway-docker%2Fghcr-stats%2Fghcr-pulls.json)](https://github.com/gnzsnz?tab=packages&repo_name=ib-gateway-docker)

> [!IMPORTANT]
> This image is moving from [IBC](https://github.com/IbcAlpha/IBC) to [ibcontroller](https://github.com/gnzsnz/ibcontroller). The change breaks existing compose and env files.
> The switch on `master` is not before 2027-01-10.
> Read the migration guide: <https://github.com/gnzsnz/ib-gateway-docker/discussions/468>
> To stay on the IBC image, pin an exact version tag published before the switch.

<img src="https://github.com/gnzsnz/ib-gateway-docker/blob/master/logo.png" height="300" class="center" alt="IB Gateway Docker"/>

## What is it?

A Docker image to run Interactive Brokers Gateway and TWS without any human
interaction in a Docker container.

It includes:

- [IB Gateway](https://www.interactivebrokers.com/en/index.php?f=16457) ([stable](https://www.interactivebrokers.com/en/trading/ibgateway-stable.php) or [latest](https://www.interactivebrokers.com/en/trading/ibgateway-latest.php))
- Trader Workstation [TWS](https://www.interactivebrokers.com/en/trading/tws-offline-installers.php) ([stable](https://www.interactivebrokers.com/en/trading/tws-offline-stable.php) or [latest](https://www.interactivebrokers.com/en/trading/tws-offline-latest.php)), from `10.26.1h`
- [IBC](https://github.com/IbcAlpha/IBC) - to control TWS/IB Gateway (simulates user input).
- [Xvfb](https://www.x.org/releases/X11R7.6/doc/man/man1/Xvfb.1.xhtml) - an X11
  virtual framebuffer to run the IB Gateway application without graphics hardware.
- [x11vnc](https://wiki.archlinux.org/title/x11vnc) - a VNC server to interact
  with the IB Gateway user interface (optional, for development / maintenance purposes).
- xrdp/XFCE environment for TWS. Built on top of [linuxserver/rdesktop](https://github.com/linuxserver/docker-rdesktop/).
- [socat](https://manpages.ubuntu.com/manpages/noble/en/man1/socat.1.html), a
  tool to accept TCP connections from non-localhost and relay them to IB Gateway
  from localhost (IB Gateway restricts connections to container's 127.0.0.1 by
  default).
- Optional remote [SSH tunnel](https://manpages.ubuntu.com/manpages/noble/en/man1/ssh.1.html)
  to provide secure connections for both IB Gateway and VNC. Only available for
  `10.19.2g-stable` and `10.25.1o-latest` or greater.
- Supports parallel execution of `live` and `paper` trading modes.
- [Secrets](#credentials) support (latest `10.29.1e`, stable `10.19.2m` or greater)
- [aarch64](#aarch64-support) support, e.g. Raspberry Pi, M1, M2, M3, ..., since `10.37.1l`/`10.39.1e`
- Execution of custom scripts during the [start-up process](#start-up-scripts).
- Works well with the [Jupyter Quant](https://github.com/quantbelt/jupyter-quant)
  Docker image.

## Supported Tags

Images are provided for [IB Gateway][1] and [TWS][2] with the following tags:

| Image| Channel  | IB Gateway Version  | IBC Version      | Docker Tags                                    |
| --- | -------- | ------------------- | ---------------- | ---------------------------------------------- |
| [ib-gateway][1] | `latest` | `${LATEST_VERSION}` | `${IBC_VERSION}` | `latest` `${LATEST_MINOR}` `${LATEST_VERSION}` |
| [ib-gateway][1] |`stable` | `${STABLE_VERSION}` | `${IBC_VERSION}` | `stable` `${STABLE_MINOR}` `${STABLE_VERSION}` |
| [tws-rdesktop][2] | `latest` | `${LATEST_VERSION}` | `${IBC_VERSION}` | `latest` `${LATEST_MINOR}` `${LATEST_VERSION}` |
| [tws-rdesktop][2] |`stable` | `${STABLE_VERSION}` | `${IBC_VERSION}` | `stable` `${STABLE_MINOR}` `${STABLE_VERSION}` |

All tags are available in the container repository for [ib-gateway][1] and
[tws-rdesktop][2]. IB Gateway and TWS share the same version numbers and tags.

The `stable` channel is rebuilt weekly with the same IB Gateway version, to pick
up Ubuntu security updates. The `stable`, minor and version tags all move to the
new image, so their digest changes even though the version does not. Pin by
digest if you need an immutable reference.
Each rebuild is listed in the GitHub release of the version's tag (for example
`v10.50.1h-stable`) with the new digests and the `cosign verify` command.

## How to use it?

Create a `docker-compose.yml` file (or include ib-gateway services in your existing
one). The sample files provided can be used as a starting point,
[ib-gateway-compose](https://github.com/gnzsnz/ib-gateway-docker/blob/master/docker-compose.yml) and
[tws-rdesktop-compose](https://github.com/gnzsnz/ib-gateway-docker/blob/master/tws-docker-compose.yml).

```yaml
name: algo-trader
services:
  ib-gateway:
    restart: always
    build:
      context: ./stable
      tags:
        - "ghcr.io/gnzsnz/ib-gateway:stable"
    image: ghcr.io/gnzsnz/ib-gateway:stable
    environment:
      TWS_USERID: ${TWS_USERID}
      TWS_PASSWORD: ${TWS_PASSWORD}
      TWS_PASSWORD_FILE: ${TWS_PASSWORD_FILE}
      TRADING_MODE: ${TRADING_MODE:-paper}
      TWS_SETTINGS_PATH: ${TWS_SETTINGS_PATH:-}
      TWS_ACCEPT_INCOMING: ${TWS_ACCEPT_INCOMING:-}
      TWS_MASTER_CLIENT_ID: ${TWS_MASTER_CLIENT_ID:-}
      READ_ONLY_API: ${READ_ONLY_API:-}
      VNC_SERVER_PASSWORD: ${VNC_SERVER_PASSWORD:-}
      TWOFA_TIMEOUT_ACTION: ${TWOFA_TIMEOUT_ACTION:-exit}
      BYPASS_WARNING: ${BYPASS_WARNING:-}
      AUTO_RESTART_TIME: ${AUTO_RESTART_TIME:-}
      AUTO_LOGOFF_TIME: ${AUTO_LOGOFF_TIME:-}
      TWS_COLD_RESTART: ${TWS_COLD_RESTART:-}
      SAVE_TWS_SETTINGS: ${SAVE_TWS_SETTINGS:-}
      RELOGIN_AFTER_TWOFA_TIMEOUT: ${RELOGIN_AFTER_TWOFA_TIMEOUT:-no}
      TWOFA_EXIT_INTERVAL: ${TWOFA_EXIT_INTERVAL:-60}
      TWOFA_DEVICE: ${TWOFA_DEVICE:-}
      EXISTING_SESSION_DETECTED_ACTION: ${EXISTING_SESSION_DETECTED_ACTION:-primary}
      ALLOW_BLIND_TRADING: ${ALLOW_BLIND_TRADING:-no}
      TIME_ZONE: ${TIME_ZONE:-Etc/UTC}
      TZ: ${TIME_ZONE:-Etc/UTC}
      CUSTOM_CONFIG: ${CUSTOM_CONFIG:-NO}
      JAVA_HEAP_SIZE: ${JAVA_HEAP_SIZE:-}
      SSH_TUNNEL: ${SSH_TUNNEL:-}
      SSH_OPTIONS: ${SSH_OPTIONS:-}
      SSH_ALIVE_INTERVAL: ${SSH_ALIVE_INTERVAL:-}
      SSH_ALIVE_COUNT: ${SSH_ALIVE_COUNT:-}
      SSH_PASSPHRASE: ${SSH_PASSPHRASE:-}
      SSH_REMOTE_PORT: ${SSH_REMOTE_PORT:-}
      SSH_USER_TUNNEL: ${SSH_USER_TUNNEL:-}
      SSH_RESTART: ${SSH_RESTART:-}
      SSH_VNC_PORT: ${SSH_VNC_PORT:-}
      START_SCRIPTS: ${START_SCRIPTS:-}
      X_SCRIPTS: ${X_SCRIPTS:-}
      IBC_SCRIPTS: ${IBC_SCRIPTS:-}
#    volumes:
#      - ${PWD}/jts.ini:/home/ibgateway/Jts/jts.ini
#      - ${PWD}/config.ini:/home/ibgateway/ibc/config.ini
#      - ${PWD}/tws_settings/:${TWS_SETTINGS_PATH:-/home/ibgateway/tws_settings}
#      - ${PWD}/ssh/:/home/ibgateway/.ssh
#      - ${PWD}/init-scripts:/home/ibgateway/init-scripts
    ports:
      - "127.0.0.1:4001:4003"
      - "127.0.0.1:4002:4004"
      - "127.0.0.1:5900:5900"

```

Create an `.env` file in the root directory. You can use the provided [.env-dist](https://github.com/gnzsnz/ib-gateway-docker/blob/master/.env-dist) as a starting point. Example `.env` file:

```bash
TWS_USERID=myTwsAccountName
TWS_PASSWORD=myTwsPassword
# see credentials section
#TWS_PASSWORD_FILE
#TWS_USERID_PAPER=
#TWS_PASSWORD_PAPER=
#TWS_PASSWORD_PAPER_FILE=
# ib-gateway
#TWS_SETTINGS_PATH=/home/ibgateway/tws_settings
# tws
#TWS_SETTINGS_PATH=/config/tws_settings
TWS_SETTINGS_PATH=
TWS_ACCEPT_INCOMING=
TRADING_MODE=paper
READ_ONLY_API=no
VNC_SERVER_PASSWORD=myVncPassword
TWOFA_TIMEOUT_ACTION=restart
TWOFA_DEVICE=
BYPASS_WARNING=
AUTO_RESTART_TIME=11:59 PM
AUTO_LOGOFF_TIME=
TWS_COLD_RESTART=
SAVE_TWS_SETTINGS=
RELOGIN_AFTER_TWOFA_TIMEOUT=yes
EXISTING_SESSION_DETECTED_ACTION=primary
ALLOW_BLIND_TRADING=no
TIME_ZONE=Europe/Zurich
CUSTOM_CONFIG=
SSH_TUNNEL=
SSH_OPTIONS=
SSH_ALIVE_INTERVAL=
SSH_ALIVE_COUNT=
SSH_PASSPHRASE=
SSH_REMOTE_PORT=
SSH_USER_TUNNEL=
SSH_RESTART=
SSH_VNC_PORT=
#START_SCRIPTS=init-scripts/start_scripts
#X_SCRIPTS=init-scripts/x_scripts
#IBC_SCRIPTS=init-scripts/ibc_scripts

```

Once `docker-compose.yml` and `.env` are in place, you can start the container with:

```bash
docker compose up
```

To get a GUI, you can use VNC for ib-gateway or RDP for TWS.

Looking for help? Please keep reading below, or go to
[discussions](https://github.com/gnzsnz/ib-gateway-docker/discussions) section for common
problems and solutions. If you have problems, please go through the [troubleshooting guide](https://github.com/gnzsnz/ib-gateway-docker/discussions/245).

## Configuration

All environment variables are shared by the IB Gateway and TWS images, unless specifically stated. The container can be configured with the following environment variables:

| Variable | Description | Default |
| --- | --- | --- |
| `TWS_USERID`  | The TWS **username**. |   |
| `TWS_PASSWORD` | The TWS **password**.  |   |
| `TWS_PASSWORD_FILE` | The file containing TWS **password**. See [credentials section](#credentials). |   |
| `TRADING_MODE` | **live** or **paper**. From `10.26.1k`, it supports **both**, which will start IB Gateway or TWS in live AND paper modes in parallel within the container. | **paper** |
| `TWS_USERID_PAPER`  | If `TRADING_MODE=both`, then this is required to pass the paper account username  | **not defined** |
| `TWS_PASSWORD_PAPER` | If `TRADING_MODE=both`, then this is required to pass the paper account password  | **not defined**  |
| `TWS_PASSWORD_PAPER_FILE` | If `TRADING_MODE=both`, then this is required to pass the paper account password. See [credentials section](#credentials).  | **not defined**  |
| `READ_ONLY_API`  | **yes** or **no**. [See IBC documentation](https://github.com/IbcAlpha/IBC/blob/master/userguide.md)  | **not defined** |
| `VNC_SERVER_PASSWORD`  | VNC server password. If not defined, then VNC server will NOT start. Specific to IB Gateway, ignored by TWS. See [credentials section](#credentials). | **not defined** (VNC disabled) |
| `VNC_SERVER_PASSWORD_FILE`  | VNC server password. If not defined, then VNC server will NOT start. Specific to IB Gateway, ignored by TWS. | **not defined** (VNC disabled) |
| `TWOFA_TIMEOUT_ACTION`      | 'exit' or 'restart'. Set to 'restart' if you set `AUTO_RESTART_TIME`. See IBC [documentation](https://github.com/IbcAlpha/IBC/blob/master/userguide.md#second-factor-authentication)  | exit  |
| `TWOFA_DEVICE` | second factor authentication device. See IBC [documentation](https://github.com/IbcAlpha/IBC/blob/c98d0bcc2ead9b8ab3900a23a707f01f8fd7dfbc/resources/config.ini#L104) | **not defined** |
| `TWOFA_EXIT_INTERVAL` | It controls how long (in seconds) IBC waits for login to complete after the user acknowledges the second factor authentication. See [IBC documentation](https://github.com/IbcAlpha/IBC/blob/38593af5193ccd634aa226cc66242adc8718b653/resources/config.ini#L147) | 60 seconds |
| `BYPASS_WARNING` | These settings relate to the corresponding 'Precautions' checkboxes in the API section of the Global Configuration dialog. Accepted values are `yes` and `no`. If not set, the existing TWS/Gateway configuration is unchanged.  | **not defined**                                      |
| `AUTO_RESTART_TIME`  | Time to restart IB Gateway; does not require daily 2FA validation. Format hh:mm AM/PM. See IBC [documentation](https://github.com/IbcAlpha/IBC/blob/master/userguide.md#ibc-user-guide) | **not defined**  |
| `AUTO_LOGOFF_TIME` | Auto-Logoff: at a specified time, TWS shuts down tidily, without restarting   | **not defined**   |
| `TWS_COLD_RESTART` | IBC >= 3.19: set this value to `<hh:mm>`. | **not defined** |
| `SAVE_TWS_SETTINGS`  | Automatically save its settings on a schedule of your choosing. You can specify one or more specific times, e.g. `SaveTwsSettingsAt=08:00   12:30 17:30`.  | **not defined**  |
| `RELOGIN_AFTER_TWOFA_TIMEOUT` | support relogin after timeout. See IBC [documentation](https://github.com/IbcAlpha/IBC/blob/master/userguide.md#second-factor-authentication) | no  |
| `EXISTING_SESSION_DETECTED_ACTION` | Set Existing Session Detected Action. See IBC [documentation](https://github.com/gnzsnz/ib-gateway-docker/blob/master/latest/config/ibc/config.ini.tmpl#L296-L329) | primary |
| `ALLOW_BLIND_TRADING` | TWS displays a dialog to warn you against blind trading. See IBC [documentation](https://github.com/IbcAlpha/IBC/blob/c98d0bcc2ead9b8ab3900a23a707f01f8fd7dfbc/resources/config.ini#L702)| no |
| `TIME_ZONE`  | Support for time zones; see your TWS `jts.ini` file for [valid values](https://ibkrguides.com/tws/usersguidebook/configuretws/configgeneral.htm) from the [tz database](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones). This sets the time zone for IB Gateway. If `jts.ini` exists, it will not be set. If `TWS_SETTINGS_PATH` is set and stored in a volume, `jts.ini` will already exist, so this will not be used. Examples: `Europe/Paris`, `America/New_York`, `Asia/Tokyo`. | "Etc/UTC"  |
| `TWS_SETTINGS_PATH` | Settings path used by IBC's parameter `--tws_settings_path`. Use with a volume to preserve settings in the volume. If `TRADING_MODE=both`, this will be the prefix for your settings, e.g. `/config/tws_settings_live` and `/config/tws_settings_paper`. |  |
| `TWS_ACCEPT_INCOMING` | See IBC documentation, possible values `accept`, `reject`, `manual` | `manual` |
| `TWS_MASTER_CLIENT_ID` | See IBC [documentation](https://github.com/IbcAlpha/IBC/blob/b866a263afec948c70352ce077e1560f3ad2b152/resources/config.ini#L349) | **not defined** |
| `CUSTOM_CONFIG` | If set to `yes`, then `run.sh` will not generate config files using env variables. You should mount config files. Use with care and only if you know what you are doing. | NO |
| `JAVA_HEAP_SIZE` | Set the Java heap. The default is 768MB; TWS might need more. Proposed value: 1024. Enter just the number; do not enter units, e.g. mb. See [Increase Memory Size for TWS](https://ibkrguides.com/tws/usersguidebook/priceriskanalytics/custommemory.htm) | **not defined**  |
| `SSH_TUNNEL` | If set to `yes`, then `socat` won't start; instead, a remote SSH tunnel is started. If set to `both`, then `socat` AND a remote SSH tunnel are started. SSH keys should be provided to the container through a `~/.ssh` volume.  | **not defined**                                      |
| `SSH_OPTIONS` | Additional options for the [SSH](https://manpages.ubuntu.com/manpages/noble/en/man1/ssh.1.html) client | **not defined** |
| `SSH_ALIVE_INTERVAL`   | [ssh](https://manpages.ubuntu.com/manpages/noble/en/man1/ssh.1.html) `ServerAliveInterval` setting. Don't set it in `SSH_OPTIONS` as this behavior is undefined. | 20   |
| `SSH_ALIVE_COUNT`  | [ssh](https://manpages.ubuntu.com/manpages/noble/en/man1/ssh.1.html) `ServerAliveCountMax` setting. Don't set it in `SSH_OPTIONS` as this behavior is undefined. | **not defined** |
| `SSH_PASSPHRASE`   | Passphrase for SSH keys. If set, the container will start `ssh-agent` and add SSH keys.   | **not defined**   |
| `SSH_PASSPHRASE_FILE`   | File containing passphrase for SSH keys. If set, the container will start `ssh-agent` and add SSH keys.   | **not defined**   |
| `SSH_REMOTE_PORT`   | Remote port for SSH tunnel. If `TRADING_MODE=both`, then `SSH_REMOTE_PORT` is set to the paper port `4002/7497`  | Same port as IB Gateway `4001/4002` or `7496/7497` |
| `SSH_USER_TUNNEL`   | `user@server` to connect to    | **not defined**   |
| `SSH_RESTART`  | Number of seconds to wait before restarting tunnel in case of disconnection.  | 5  |
| `SSH_VNC_PORT`   | If set, then a remote SSH tunnel will be created with remote port equal to `SSH_VNC_PORT`. Specific to IB Gateway, ignored by TWS.  | **not defined**   |
| `SSH_RDP_PORT`  | If set, then a remote SSH tunnel will be created with remote port equal to `SSH_RDP_PORT`. Specific to TWS, ignored by IB Gateway.  | **not defined** |
| `PUID` | User `uid` for user `abc` (linuxserver default user name). Specific to TWS, ignored by IB Gateway. | 1000   |
| `PGID` | User `gid` for user `abc` (linuxserver default user name). Specific to TWS, ignored by IB Gateway.  | 1000   |
| `RDP_PASSWORD` | Password for user `abc` (linuxserver default user name). Specific to TWS, ignored by IB Gateway. | abc  |
| `RDP_PASSWORD_FILE` | File containing password for user `abc` (linuxserver default user name). Specific to TWS, ignored by IB Gateway. See [credentials section](#credentials). | abc  |
| `START_SCRIPTS` | Directory with bash scripts to run **before** X environment is up. See [start-up scripts](#start-up-scripts) | **not defined** |
| `X_SCRIPTS` | Directory with bash scripts to run **after** X environment is running. See [start-up scripts](#start-up-scripts) | **not defined** |
| `IBC_SCRIPTS` | Directory with bash scripts to run **after** IBC is running. See [start-up scripts](#start-up-scripts) | **not defined** |

## Ports

The following ports will be available in the ib-gateway container and on the Docker host:

| Port | Description  |
| ---- | ---- |
| 4003 | TWS API port for live accounts. Through socat, internal TWS API port 4001. Mapped **externally** to 4001 in sample `docker-compose.yml`.  |
| 4004 | TWS API port for paper accounts. Through socat, internal TWS API port 4002. Mapped **externally** to 4002 in sample `docker-compose.yml`. |
| 5900 | The VNC server port, when `VNC_SERVER_PASSWORD` is defined. |

The TWS image uses the following ports:

| Port | Description   |
| ---- | --- |
| 7498 | TWS API port for live accounts. Through socat, internal TWS API port 7496. Mapped **externally** to 7496 in sample `tws-docker-compose.yml`.  |
| 7499 | TWS API port for paper accounts. Through socat, internal TWS API port 7497. Mapped **externally** to 7497 in sample `tws-docker-compose.yml`. |
| 3389 | Port for RDP server. Mapped **externally** to 3370 in sample `tws-docker-compose.yml`.  |

The utility [socat](https://manpages.ubuntu.com/manpages/noble/en/man1/socat.1.html) is used to publish the TWS API ports from the container's `127.0.0.1:4001/4002` to the container's `0.0.0.0:4003/4004`; the sample `docker-compose.yml` maps those container ports back to `4001/4002` on the host. This way any application can use the "standard" IB Gateway ports. For TWS, the ports are published from the container's `127.0.0.1:7496/7497` to the container's `0.0.0.0:7498/7499`, and `tws-docker-compose.yml` maps those container ports back to `7496/7497` on the host.

Note that with the above `docker-compose.yml`, ports are only exposed on localhost of the Docker host (127.0.0.1), not to the host network. To expose them to the host network, change the port mappings accordingly (remove the '127.0.0.1:'). **Attention**: See [Leaving localhost](#leaving-localhost).

## Using TWS

From `10.26.1h` it's possible to run TWS in a container. [tws-rdesktop](https://github.com/gnzsnz/ib-gateway-docker/pkgs/container/tws-rdesktop) image provides a desktop environment that allows you to use TWS.

### Performance considerations for TWS

[tws-rdesktop](https://github.com/gnzsnz/ib-gateway-docker/pkgs/container/tws-rdesktop) has the following recommended settings:

In [tws-docker-compose.yml](https://github.com/gnzsnz/ib-gateway-docker/blob/master/tws-docker-compose.yml):

- shm_size: "1gb"
- `seccomp:unconfined`
- `apparmor:unconfined`, required. Docker's default AppArmor profile blocks the sandboxed SVG icon loader GNOME/XFCE uses, which can crash the desktop session mid-use.
- `JAVA_HEAP_SIZE`: Depending on your TWS setup, you might need to increase it. See [Increase Memory Size for TWS](https://ibkrguides.com/tws/usersguidebook/priceriskanalytics/custommemory.htm)
- Volumes: set a volume for `/tmp`, e.g. `tws_tmp:/tmp`.
- Volumes: set a volume for `/config`.

The start-up script will disable XFCE compositing, as this has a significant impact on performance.

## Customizing the image

Most if not all of the settings needed to run IB Gateway in a container are available as environment variables.

However, if you need to go beyond what's available, the image can be customized by overriding the default configuration files with custom ones. To do this, you must set the environment variable `CUSTOM_CONFIG=yes`. By setting `CUSTOM_CONFIG=yes`, the `run.sh` script will not replace environment variables in config files. You must provide config files ready to be used by IB Gateway/TWS and IBC. Please make sure that you are familiar with [IBC](https://github.com/IbcAlpha/IBC/blob/master/userguide.md) settings.

IB Gateway and IBC config file locations:

| App  | Config file  | Default  |
| --- | --- | --- |
| IB Gateway | /home/ibgateway/Jts/jts.ini    | [jts.ini](https://github.com/gnzsnz/ib-gateway-docker/blob/master/image-files/config/ibgateway/jts.ini.tmpl) |
| IBC  | /home/ibgateway/ibc/config.ini | [config.ini](https://github.com/gnzsnz/ib-gateway-docker/blob/master/image-files/config/ibc/config.ini.tmpl) |

For the TWS image, the config file locations are:

| App | Config file  | Default  |
| --- | --- | --- |
| TWS | /opt/ibkr/jts.ini   | [jts.ini](https://github.com/gnzsnz/ib-gateway-docker/blob/master/image-files/config/ibgateway/jts.ini.tmpl) |
| IBC | /opt/ibc/config.ini | [config.ini](https://github.com/gnzsnz/ib-gateway-docker/blob/master/image-files/config/ibc/config.ini.tmpl) |

Sample settings:

```yaml
...
    environment:
      - CUSTOM_CONFIG: yes
...
    volumes:
      - ${PWD}/config.ini:/home/ibgateway/ibc/config.ini
      - ${PWD}/jts.ini:/home/ibgateway/Jts/jts.ini # for IB Gateway
      - ${PWD}/jts.ini:/opt/ibkr/jts.ini # for TWS
      - ${PWD}/config.ini:/opt/ibc/config.ini # for TWS
...
```

### Preserve settings across containers

You can preserve IB Gateway configuration by setting the environment variable
`TWS_SETTINGS_PATH` and mounting a volume:

```yaml
...
    environment:
      - TWS_SETTINGS_PATH: /home/ibgateway/tws_settings # IB Gateway
      - TWS_SETTINGS_PATH: /config/tws_settings # tws rdesktop
...
    volumes:
      - ${PWD}/tws_settings:/home/ibgateway/tws_settings # IB Gateway
      - ${PWD}/config:/config # for TWS we use linuxserver /config volume
...

```

For TWS it's recommended to use `TWS_SETTINGS_PATH`, as there is a good amount
of data written to disk.

**Important**: When you save your config in a volume, the file `jts.ini` will be
saved. `TIME_ZONE` will only be applied to `jts.ini` if the file does not
exist (first run), but not once the file exists. This is to avoid overwriting
your settings.

## Start-up scripts

You can run scripts during start-up to automate tasks or install additional
tools. This can be done by setting the environment variables `START_SCRIPTS`,
`X_SCRIPTS` and `IBC_SCRIPTS` to a path containing start-up scripts.
Script files should have a `.sh` extension. Files will be executed in
order, so `00-script.sh` will be executed before `99-other-script.sh`.
The start-up directory should be available in the container through a volume.

For example, for `ib-gateway`:

```bash
# .env file
START_SCRIPTS=init-scripts/start_scripts
X_SCRIPTS=init-scripts/x_scripts
IBC_SCRIPTS=init-scripts/ibc_scripts
```

and a volume in `docker-compose.yml`

```yaml
  volumes:
    - ${PWD}/init-scripts:/home/ibgateway/init-scripts
```

For TWS, you can set your `.env` file as in the example and create a directory
with your scripts in `/config/init-scripts/`. In TWS, `$HOME=/config/`, while
ib-gateway uses `$HOME=/home/ibgateway`.

The start-up process will search for start-up scripts in `$HOME/START_SCRIPTS`,
`$HOME/X_SCRIPTS` and `$HOME/IBC_SCRIPTS`.

Scripts in the `$HOME/START_SCRIPTS` directory will run before the X environment
is up. Scripts in `$HOME/X_SCRIPTS` will run once the X environment is up, and
scripts in `$HOME/IBC_SCRIPTS` will run once IBC runs. Take into account that
scripts will run as soon as possible, so you might need to wait for the X
environment to be fully up or for IBC to complete the IB Gateway/TWS start-up
process.

## Security Considerations

### Leaving localhost

The IB API protocol is based on an unencrypted, unauthenticated, raw TCP socket
connection between a client and the IB Gateway. If the port to IB API is open
to the network, every device on it (including potential rogue devices) can access
your IB account via the IB Gateway.

Because of this, the default `docker-compose.yml` only exposes the IB API port
to **localhost** on the Docker host, not to the whole network.

If you want to connect to IB Gateway from a remote device, consider adding an
additional layer of security (e.g. TLS/SSL or an SSH tunnel) to protect the
'plain text' TCP sockets against unauthorized access or manipulation.

#### Possible IB API port configurations

Some examples of possible configurations:

- Available on `localhost`; this is the default setup provided in [docker-compose.yml](https://github.com/gnzsnz/ib-gateway-docker/blob/master/docker-compose.yml).
  Suitable for testing. It does not expose the API port to the host network; the host must be trusted.
- Available on the host network. Insecure configuration, suitable for short
  tests in a secure network. **Not recommended**.

  ```yaml
  ports:
    - "4001:4003"
    - "4002:4004"
    - "5900:5900"
  ```

- Available to other services in the same Docker network. Services with access
  to the `trader` network can access IB Gateway through the hostname `ib-gateway`
  (same as the service name). Secure setup, although the host should be trusted.

  ```yaml
  services:
    ib-gateway:
      networks:
        - trader
  #    ports: # commented out
  #      - "4001:4003"
  #      - "4002:4004"
  #      - "5900:5900"
  networks:
    trader:
  ```

- SSH tunnel: enable the SSH tunnel as explained in the [SSH tunnel](#ssh-tunnel)
  section. This will only make the IB API port available through a secure SSH
  tunnel. Secure option if utilized correctly.

### SSH Tunnel

You can optionally set up an SSH tunnel to avoid exposing the IB Gateway port.
The container DOES NOT run an SSH server (sshd). Instead, it creates a
[remote tunnel](https://manpages.ubuntu.com/manpages/noble/en/man1/ssh.1.html)
with an SSH client: it connects to an SSH server and exposes the IB Gateway
port there.

An example setup would be to run
[ib-gateway-docker](https://github.com/gnzsnz/ib-gateway-docker) with a
sidecar [SSH bastion](https://github.com/gnzsnz/docker-bastion) and a
[jupyter-quant](https://github.com/gnzsnz/jupyter-quant), which provides a
fully working algorithmic trading environment. In simple terms, IB Gateway opens
a **remote** port on the SSH bastion and listens for connections on it.
[jupyter-quant](https://github.com/gnzsnz/jupyter-quant) opens a **local**
port that is tunneled to the bastion on the same port opened by
ib-gateway-docker. This combination of tunnels exposes the IB API port to
[jupyter-quant](https://github.com/gnzsnz/jupyter-quant), making it available
for use with [ib_insync](https://github.com/erdewit/ib_insync). The only port
available to the outside world is the
[SSH bastion](https://github.com/gnzsnz/docker-bastion) port, which has hardened
security defaults and cryptographic key authentication.

Sample SSH tunnels for reference:

```bash
# on ib gateway - this is managed by the container
ssh -NR 4001:localhost:4001 ibgateway@bastion
# on jupyter-quant container.
eval $(ssh-agent) # start agent
ssh-add # add keys to agent
#  -f will send it to background
ssh -o ServerAliveInterval=20 -o ServerAliveCountMax=3 -fNL 4001:localhost:4001 jupyter@bastion
# on desktop connect to VNC
ssh -o ServerAliveInterval=20 -o ServerAliveCountMax=3 -NL 5900:localhost:5900 trader@bastion
```

It would look like this

```text
       _____________
      |  IB Gateway | \   :4001
       -------------  |
                      |
      _____________   |
      | SSH Bastion | /   :4001
      -------------   \
                       |
                       |
      _______________  |
     | Jupyter Quant |/  :4001
      ---------------
```

`ib-gateway-docker` uses `ServerAliveInterval` and `ServerAliveCountMax` SSH
settings to keep the tunnel open. Additionally, it will restart the tunnel
automatically if it's stopped, and will keep trying to restart it.

**Minimal SSH tunnel setup**:

- `SSH_TUNNEL`: Set it to `yes`. This will NOT start `socat`; it will only
  start an SSH tunnel.
- `SSH_USER_TUNNEL`: The user name that SSH should use. It should be in the
  form `user@server`.
- `SSH_PASSPHRASE`: Not mandatory, but strongly recommended. If set, it will
  start `ssh-agent` and add SSH keys to the agent. `ssh` will use `ssh-agent`.

In addition to the environment variables listed above, you need to pass SSH
keys to the `ib-gateway-docker` container. This is achieved through a volume
mount:

```yaml
...
    volumes:
      - ${PWD}/ssh:/home/ibgateway/.ssh # IB Gateway
      - ${PWD}/config/ssh:/config/.ssh # TWS
...
```

The TWS image will search for SSH keys in the `HOME` directory, so store keys in `/config/.ssh`.

Make sure that:

- you copy SSH keys with a standard name, e.g. `~/.ssh/id_rsa`, `~/.ssh/id_ecdsa`,
  `~/.ssh/id_ecdsa_sk`, `~/.ssh/id_ed25519`, `~/.ssh/id_ed25519_sk`, or `~/.ssh/id_dsa`
- keys should have proper permissions, e.g. `chmod 600 -R $PWD/ssh/*`
- you need a `$PWD/ssh/known_hosts` file. Or pass `SSH_OPTIONS=-o
  StrictHostKeyChecking=no`, although this last option is **NOT recommended**
  for a production environment.
- please make sure that you are familiar with
  [SSH tunnels](https://manpages.ubuntu.com/manpages/noble/en/man1/ssh.1.html).

### Credentials

This image does not contain or store any user credentials.

They are provided as environment variables during container start-up, and
the host is responsible for properly protecting them.

From `10.29.1e` and `10.19.2m` it's possible to use `docker secrets`. If the
`_FILE` environment variable is defined, then that file will be used to get
credentials.

Sample `docker-compose.yml`:

```yml
name: algo-trader
services:
  ib-gateway:
  ...
  environment:
    ...
    TWS_PASSWORD_FILE: /run/secrets/tws_password
    SSH_PASSPHRASE_FILE: /run/secrets/ssh_passphrase
    VNC_SERVER_PASSWORD_FILE: /run/secrets/vnc_password
    ...
  secrets:
    - tws_password
    - ssh_passphrase
    - vnc_password
  ...
secrets:
  tws_password:
    file: tws_password.txt
  ssh_passphrase:
    file: ssh_password.txt
  vnc_password:
    file: vnc_password.txt

```

In the Discussions section, you will find full examples for [ib-gateway](https://github.com/gnzsnz/ib-gateway-docker/discussions/103) and [tws-rdesktop](https://github.com/gnzsnz/ib-gateway-docker/discussions/105).

### RDP

[tws-rdesktop][2] will create a new TLS certificate every time the container
starts. You can create your own certificate by following these
[instructions](https://github.com/gnzsnz/ib-gateway-docker/discussions/104).
Once these steps are in place, the same TLS certificate will be used every
time, which will allow you to trust it in your RDP client.

## Troubleshooting socat and SSH

In case you experience problems with the API connection, you can restart the `socat` process:

```bash
docker exec -it algo-trader-ib-gateway-1 pkill -x socat
```

After `SSH_RESTART` seconds, `socat` will restart the connection. If
`SSH_RESTART` is not set, the default restart period is 5 seconds.

For the SSH tunnel:

```bash
docker exec -it algo-trader-ib-gateway-1 pkill -x ssh
```

The SSH tunnel will restart after 5 seconds if `SSH_RESTART` is not set, or
after the number of seconds defined in `SSH_RESTART`.

## aarch64 support

IBKR has started releasing an installer for `linux-arm`, and this image uses
it. The official installer is for `ib-gateway`, but we also provide a TWS
image. Please note that the TWS image might have unexpected bugs.

Please go to the Discussions section to see common problems. Avoid creating
issues unless you have empirically confirmed that there is a bug. "It does not
work for me" is not a bug.

To use aarch64 you just need to run:

```bash
# ib-gateway
docker compose up

# TWS
docker compose -f tws-docker-compose.yml up
```

This will pull the right image for aarch64 architecture.

## IB Gateway installation files

Note that the
[Dockerfile](https://github.com/gnzsnz/ib-gateway-docker/blob/master/Dockerfile)
**does not download IB Gateway installer files from the IB homepage but from the
[GitHub releases](https://github.com/gnzsnz/ib-gateway-docker/releases) of this
project**.

This is because it should be possible to (re-)build the image targeting a
specific Gateway version, but IB only provides download links for the `latest`
or `stable` version (there is no 'old version' download archive).

The installer files stored on
[releases](https://github.com/gnzsnz/ib-gateway-docker/releases) have been
downloaded from the IB homepage and renamed to reflect the version.

If you feel adventurous and want to download the Gateway installer directly from
the IB homepage, or want to use your local installation file, change this line
in [Dockerfile](https://github.com/gnzsnz/ib-gateway-docker/blob/master/Dockerfile)
`RUN curl -sSL
https://github.com/gnzsnz/ib-gateway-docker/raw/gh-pages/ibgateway-releases/ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh
--output ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh` to download
(or copy) the file from the source you prefer.

**Example:** change it to `RUN curl -sSL https://download2.interactivebrokers.com/installers/ibgateway/stable-standalone/ibgateway-stable-standalone-linux-x64.sh --output ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh` to use the current stable version from the IB homepage.

### How to build locally step by step

1. Clone this repo

    ```bash
      git clone https://github.com/gnzsnz/ib-gateway-docker
    ```

1. Change the Dockerfile to use your local IB Gateway installer file, instead of
   loading it from this project's releases: Open `Dockerfile` in an editor and
   replace these lines:

   ```docker
   RUN curl -sSL https://github.com/gnzsnz/ib-gateway-docker/raw/gh-pages/ibgateway-releases/ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh \
       --output ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh
   RUN curl -sSL https://github.com/gnzsnz/ib-gateway-docker/raw/gh-pages/ibgateway-releases/ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh.sha256 \
       --output ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh.sha256
   ```

   with

   ```docker
   COPY ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh
   ```

1. Remove `RUN sha256sum --check
   ./ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh.sha256` from
   the Dockerfile (unless you want to keep the checksum check).
1. Download IB Gateway and name the file
   `ibgateway-${IB_GATEWAY_VERSION}-standalone-linux-x64.sh`, where
   `${IB_GATEWAY_VERSION}` must match the version configured in the `Dockerfile`
   (first line).
1. Download IBC and name the file `IBCLinux-${IBC_VERSION}.zip`, where
   `${IBC_VERSION}` must match the version configured in the `Dockerfile`.
1. Build and run: `docker-compose up --build`

[1]: https://github.com/users/gnzsnz/packages/container/package/ib-gateway "ib-gateway"
[2]: https://github.com/gnzsnz/ib-gateway-docker/pkgs/container/tws-rdesktop "tws-rdesktop"

## Repo stats

Repository stars over time.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/gnzsnz/ib-gateway-docker/star-history/assets/my-star-history/star-history-dark.svg">
  <img alt="Repository stars over time" src="https://raw.githubusercontent.com/gnzsnz/ib-gateway-docker/star-history/assets/my-star-history/star-history-light.svg">
</picture>
