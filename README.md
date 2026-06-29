# kbaux

ZMK fork adding an I2S aux port with BT LE audio transport. Dev board: nrf5340dk.

## Devcontainer commands

```bash
devcontainer up --workspace-folder .
```
Start the container. Run this first, or after "container is not running" errors.

```bash
devcontainer exec --workspace-folder . <command>
```
Run a one-off command inside the container.

```bash
devcontainer exec --workspace-folder . bash -c "cd app && west build -p -b nrf5340dk/nrf5340/cpuapp -- -DSHIELD=kbaux"
```
Build the firmware.

```bash
devcontainer exec --workspace-folder . bash
```
Open an interactive shell inside the container.
