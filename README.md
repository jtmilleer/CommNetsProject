# Networked Tic Tac Toe

A simple client and server that talk over TCP sockets.

## Running

Start the server with a port number:

```
python server.py 5000
```

In another terminal, start a client:

```
python client.py 5000
```

To connect to a server on another machine, add its IP address:

```
python client.py 5000 192.168.1.20
```

Type a message and press Enter to send it. Type `quit` to disconnect.

## Stopping the server

Press Ctrl+C. On Windows, if that does nothing, press Ctrl+Break or close the terminal.
