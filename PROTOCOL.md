# LED Display Protocol

## USB Packet Protocol for MSR-101U Device (Darkflash DN360D AIO LED Display)

### Packet Structure (64 bytes total)
- **Header Section (3 bytes):**
  - Byte 0: Sequence Number (0-255)
  - Byte 1: Reserved/Status (0x00)
  - Byte 2: Command/Flag (0x01)

### Display Control Section (12 bytes):
- **Bytes 24-35**: Display segment enable bits
  - Each bit controls a specific display segment
  - Bit 1 enables the corresponding display segment
  - Controls 8-segment display output

### Digit Segment:

      --- a ---
     |         |
     f         b
     |         |
      --- g ---
     |         |
     e         c
     |         |
      --- d ---


### Display Section: 

#### Freequency Display

- MHZ -> Packet[24]: 1 << 3, <Always On>

- D0  -> Packet[24]: 1 << (0:b, 1:g, 2:c, 4:a, 5:f, 6:e, 7:d)
- D1  -> Packet[25]: 1 << (0:b, 1:g, 2:c, 4:a, 5:f, 6:e, 7:d)

- Right Bottom Dot -> Packet[25]: 1 << 3, <Always On>

- D2  -> Packet[26]: 1 << (0:b, 1:g, 2:c, 4:a, 5:f, 6:e, 7:d)
- D3  -> Packet[27]: 1 << (0:b, 1:g, 2:c, 4:a, 5:f, 6:e, 7:d)

- Outer Ring -> Packet[27]: 1 << 3, <Always On>

#### RAM Display

- %  -> Packet[28]: 1 << 3, <Always On>
- D0 -> Packet[28]: 1 << (0:b, 1:g, 2:c, 4:a, 5:f, 6:e, 7:d)
- D1 -> Packet[29]: 1 << (0:b, 1:g, 2:c, 4:a, 5:f, 6:e, 7:d)

- Ram Ring -> Packet[30]: 1 << 2, <Always On>

- Most Significant 1 Digit -> Packet[30]: 1 << 1

- Ram Text ->  Packet[30]: 1 << 0, <Always On>

#### CPU Display

- CPU Ring -> Packet[30]: 1 << 3, <Always On>
- % -> Packet[30]: 1 << 7, <Always On>

- D0 -> Packet[30]: 1 << (4:b, 6:c, 5:g)
     -> Packet[31]: 1 << (1:f, 2:e, 0:a, 3:d)

- D1 -> Packet[31]: 1 << (4:b, 6:c, 5:g) 
     -> Packet[32]: 1 << (d:3, e:2, f:1, a:0)

- Most Significant 1 Digit -> Packet[31]: 1 << 7
- CPU Text -> Packet[34]: 1 << 7, <Always On>

#### Temperature Display

- Degree C -> Packet[32]: 1 << 7, <Always On>

- Point D0: -> Packet[32]: 1 << (4:b, 6:c, 5:g)
            -> Packet[33]: 1 << (1:f, 2:e, 0:a, 3:d)

- Decimal Point: Packet[33]: 1 << 7, <Always On>

- D0 -> Packet[33]: 1 << (4:b, 6:c, 5:g) 
     -> Packet[34]: 1 << (d:3, e:2, f:1, a:0)

- D1 -> Packet[34]: 1 << (4:b, 6:c, 5:g) 
     -> Packet[35]: 1 << (d:3, e:2, f:1, a:0)

