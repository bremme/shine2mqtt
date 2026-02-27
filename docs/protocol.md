# Growatt TCP Protocol

This document describes the Growatt TCP protocol.

## Protocol Basics

![Growatt TCP Protocol](img/growatt-tcp-protocol.png)

Growatt's protocol is based on Modbus TCP, but with some customizations:

- **Protocol ID**: Modbus always uses 0. Growatt uses 2, 5, or 6 to indicate protocol version.
- **Function Codes**: Some codes match Modbus, others are Growatt-specific.
- **Encryption**: Unlike standard Modbus TCP, Growatt obfuscates the data for protocol 6.
- **CRC**: Unlike standard Modbus TCP, Growatt appends a CRC for protocol 5 and 6.
- **Data structure**: The data structure is often also somewhat different compared to Modbus TCP.

### Protocol Versions

Growatt uses three protocol versions, indicated by the Protocol ID field. The differences between the version are listed in the table below:

| Feature     | Protocol 02 | Protocol 05 | Protocol 06 |
|-------------|-------------|-------------|-------------|
| Encryption  | No          | Yes         | Yes         |
| Padding     | No          | No          | Yes         |
| CRC         | No          | Yes         | Yes         |

* Encryption
  * The MBAP header and function code (FC) are always unencrypted
  * The data (payload) is encrypted for protocol 5 and 6 using a static XOR mask.
* CRC
  * CRC is appended at the end for protocols 5 and 6.
* Padding
  * Protocol 6 adds some padding to the data preamble

### Function Codes

The table below lists the main function codes used in the Growatt protocol:

| Name                           | Code (hex) | Standard Modbus | Type | Description                |
|--------------------------------|------------|------|------------|-----------------------------------|
| ANNOUNCE                       | 0x03       | No   | periodic   | Send holding registers data       |
| DATA                           | 0x04       | No   | periodic   | Send Input registers data         |
| BUFFERED_DATA                  | 0x50       | No   | periodic   | Same as DATA, but when original messages was not acknowledged  |
| PING                           | 0x16       | No   | periodic   | Ping                              |
| SET_CONFIG                     | 0x18       | No   | datalogger | Write datalogger register         |
| GET_CONFIG                     | 0x19       | No   | datalogger | Read datalogger register          |
| READ_MULTIPLE_HOLDING_REGISTERS| 0x05       | No   | inverter   | Read multiple holding registers   |
| WRITE_SINGLE_HOLDING_REGISTER  | 0x06       | Yes  | inverter   | Write single holding register     |
| WRITE_MULTIPLE_HOLDING_REGISTERS| 0x10      | Yes  | inverter   | Write multiple holding registers  |

> Read multiple holding registers is a standard Modbus message, but it should use function code 0x03. Since Growatt already uses 0x03 to send the announce message, 0x05 is used as an alternative.

## Periodic messages send by datalogger

There are four messages that are pushed periodically by the datalogger to the server:

| Datalogger Message     | Server Response | Interval                   |
|------------------------|-----------------|----------------------------|
| Announce message       | Ack message     | 30s while not acknowledged |
| Data message           | Ack message     | 5m (default) configurable  |
| Buffered data message  | Ack message     | when Data message is not acknowledged |
| Ping message           | Ping message    | 3m                         |

The diagram below shows the (byte) structure of the periodic messages:

![Growatt periodic messages](img/growatt-periodic-messages.png)

The Announce, Data and Buffered Data messages contain a **preamble** which contain the datalogger serial, inverter serial and a timestamp. Depending on the protocol version paddings can be added in between:

![Announce, (Buffered) Data preamble](img/growatt-announce-data-preamble.png)


## Requests from server to datalogger

Besides the periodic messages the server can also request or update data sending specific messages. The datalogger acts as a bridge between the server and the inverter. So a distinction can be made between messages which read/write data on the datalogger itself or read/write data on the inverter.


### Datalogger message

It is possible to change settings on the datalogger by reading or writing to the datalogger registers:

![Datalogger requests](img/growatt-datalogger-requests.png)

The most relevant one is probably the `update_interval` setting at register 4.

### Inverter message

On the inverter 3 typical Modbus messages are implemented:

* Read multiple holding registers
* Write singel holding register
* Write multiple holding registers

![Inverter requests](img/growatt-inverter-requests.png)
