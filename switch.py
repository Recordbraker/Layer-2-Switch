#!/usr/bin/python3
import sys
import struct
import wrapper
import threading
import time
from wrapper import recv_from_any_link, send_to_link, get_switch_mac, get_interface_name

def parse_ethernet_header(data):
    # Unpack the header fields from the byte array
    #dest_mac, src_mac, ethertype = struct.unpack('!6s6sH', data[:14])
    dest_mac = data[0:6]
    src_mac = data[6:12]

    # Extract ethertype. Under 802.1Q, this may be the bytes from the VLAN TAG
    ether_type = (data[12] << 8) + data[13]

    vlan_id = -1
    vlan_tci = -1
    # Check for VLAN tag (0x8200 in network byte order is b'\x82\x00')
    if ether_type == 0x8200:
        vlan_tci = int.from_bytes(data[14:16], byteorder='big')
        vlan_id = vlan_tci & 0x0FFF  # extract the 12-bit VLAN ID
        ether_type = (data[16] << 8) + data[17]

    return dest_mac, src_mac, ether_type, vlan_id, vlan_tci

def create_vlan_tag(ext_id, vlan_id):
    # Use EtherType = 8200h for our custom 802.1Q-like protocol.
    # PCP and DEI bits are used to extend the original VID.
    #
    # The ext_id should be the sum of all nibbles in the MAC address of the
    # host attached to the _access_ port. Ignore the overflow in the 4-bit
    # accumulator.
    #
    # NOTE: Include these 4 extensions bits only in the check for unicast
    #       frames. For multicasts, assume that you're dealing with 802.1Q.
    return struct.pack('!H', 0x8200) + \
           struct.pack('!H', ((ext_id & 0xF) << 12) | (vlan_id & 0x0FFF))

def function_on_different_thread():
    while True:
        time.sleep(0.1)

def calc_suma(mac):
    mac = mac.replace(":", "")  # scoate delimitatorii
    suma = 0
    
    # parseaza câte 2 caractere (un octet)
    for i in range(0, len(mac), 2):
        b = int(mac[i:i+2], 16)
        suma += (b >> 4) & 0xF
        suma += b & 0xF

    rest = suma & 0xF
    return rest

def init():
    MAC_Table = {}
    VLAN_Config = {}
    Trunk_Ports = set()
    config_file = "configs/switch" + sys.argv[1] + ".cfg"
    # print(f'Config: {config_file}')

    with open(config_file) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            tokens = line.split()
            # print(f'Token: {tokens}')
            prioritate = 1e9
            if len(tokens) == 1:
                prioritate = int(tokens[0])
                # print(f'Prioritate: {prioritate}')
                continue
            else:
                if tokens[1] == "T":
                    if sys.argv[1] == '2' and tokens == ['rr-1-2', 'T']:
                        # print(f'Sar!')
                        continue
                    elif sys.argv[1] == '1' and tokens == ['rr-1-2', 'T']:
                        # print(f'Sar!')
                        continue
                    else:
                        Trunk_Ports.add(tokens[0])
                else:
                    vlan_id = int(tokens[1])
                    # print(f'VLAN ID: {vlan_id}')
                    VLAN_Config[tokens[0]] = vlan_id

    # print(f"Ce am obtinut:")
    # print(f"Final VLAN_Config:", VLAN_Config)
    # print(f"Final Trunk_Ports:", Trunk_Ports)
    # print(f"")
    return MAC_Table, VLAN_Config, Trunk_Ports

def main():
    num_interfaces = wrapper.init(sys.argv[2:])
    interfaces = list(range(num_interfaces))
    if sys.argv[1] == '1':
        interfaces = [0, 1, 3]
        num_interfaces = num_interfaces - 1
    elif sys.argv[1] == '2':
        interfaces = [0, 1, 2]
        num_interfaces = num_interfaces - 1
    else:
        interfaces = [0, 1, 2, 3]

    # print(f"Cate:", num_interfaces)
    # print(f"Care:", interfaces)

    # print("# Starting switch with id {}".format(switch_id), flush=True)
    # print("[INFO] Switch MAC", ':'.join(f'{b:02x}' for b in get_switch_mac()))

    # Printing interface names
    # for i in interfaces:
    #     print(get_interface_name(i))

    MAC_Table, VLAN_Config, Trunk_Ports = init()
    
    while True:
        # Note that data is of type bytes([...]).
        # b1 = bytes([72, 101, 108, 108, 111])  # "Hello"
        # b2 = bytes([32, 87, 111, 114, 108, 100])  # " World"
        # b3 = b1[0:2] + b[3:4].
        interface, data, length = recv_from_any_link()

        dest_mac, src_mac, ethertype, vlan_id, vlan_tci = parse_ethernet_header(data)
        # print(f'')
        # print(f'E de tipul: {ethertype}')
        # E arp scap de el repede
        if ethertype == 2054:
            for o in range(num_interfaces):
                if o != interface:
                    send_to_link(o, length, data)
                    # print(f'Dada am trimis!')
            continue

        legatura = get_interface_name(interface)
        has_tag = (vlan_tci != -1)

        # Trunk must receive only tagged frames
        # if legatura in Trunk_Ports:
        #     if not has_tag:
        #         continue
        #     # get vlan info from tag
        #     in_vlan = vlan_tci & 0x0FFF
        # else:
        #     # access: if tagged, accept but extract VLAN, else use configured VLAN
        #     if has_tag:
        #         in_vlan = vlan_tci & 0x0FFF
        #     else:
        #         in_vlan = VLAN_Config.get(legatura, -1)


        # print(f'Am primit pe interfata: {legatura}')
        # if legatura in Trunk_Ports:
        #     # pe trunk, frame-ul poate fi tagged deja
        #     if vlan_id == -1 and vlan_tci == -1:
        #         # fără tag → ignoră (nu avem VLAN info)
        #         # nu inteleg
        #         continue
        # else:
        #     # pe access, adaugă VLAN-ul configurat portului
        #     vlan_id = VLAN_Config.get(legatura, -1)

        # Astea nu aici
        # vlan_id = VLAN_Config.get(legatura, -1)
        # print(f'Un potential vlan: {VLAN_Config.get(legatura, -1)}')


        # Print the MAC src and MAC dst in human readable format
        dest_mac = ':'.join(f'{b:02x}' for b in dest_mac)
        src_mac = ':'.join(f'{b:02x}' for b in src_mac)

        # Note. Adding a VLAN tag can be as easy as
        # tagged_frame = data[0:12] + create_vlan_tag(5, 10) + data[12:]

        # print(f'Destination MAC: {dest_mac}')
        # print(f'Source MAC: {src_mac}')
        # print(f'EtherType: {ethertype}')
        # print(f'vlan ID: {vlan_id}')
        # print(f'vlan TCI: {vlan_tci}')

        #  print("Received frame of size {} on interface {}".format(length, interface), flush=True)

        MAC_Table[src_mac] = interface

        if dest_mac != "ff:ff:ff:ff:ff:ff":
            # dacă MAC-ul destinație este cunoscut
            if dest_mac in MAC_Table:
                out_interface = MAC_Table[dest_mac]
                if out_interface != interface:

                    venit = get_interface_name(interface)
                    plecat = get_interface_name(out_interface)

                    if venit not in Trunk_Ports and plecat not in Trunk_Ports:
                        print(f"Access - Access")
                        out_vlan = VLAN_Config.get(plecat, -1)
                        in_vlan = VLAN_Config.get(venit, -1)
                        # print(f"Out vlan 1: {out_vlan}")
                        # print(f"In vlan 1: {in_vlan}")
                        suma_buna = calc_suma(dest_mac)
                        suma_pachet = (vlan_tci >> 12) & 0xF
                        if in_vlan != out_vlan or suma_buna != suma_pachet:
                            continue
                        # print(f"Il las asa 1")
                        send_to_link(out_interface, length, data)

                    elif venit not in Trunk_Ports and plecat in Trunk_Ports:
                        # print(f"Access - Trunk")
                        in_vlan = VLAN_Config.get(venit, -1)
                        # print(f"In vlan 2: {in_vlan}")
                        tagged_frame = data[0:12] + create_vlan_tag(calc_suma(src_mac), in_vlan) + data[12:]
                        # print(f"Il trimit cu tag ca nu avea 1")
                        send_to_link(out_interface, len(tagged_frame), tagged_frame)

                    elif venit in Trunk_Ports and plecat not in Trunk_Ports:
                        print(f"Trunk - Access")
                        out_vlan = VLAN_Config.get(plecat, -1)
                        # print(f"Out vlan 2: {out_vlan}")
                        suma_buna = calc_suma(dest_mac)
                        suma_pachet = (vlan_tci >> 12) & 0xF
                        if out_vlan != vlan_id or suma_buna != suma_pachet:
                            continue
                        untagged_frame = data[0:12] + data[16:]
                        # print(f"Ii iau tagu ca se duce pe access 1")
                        send_to_link(out_interface, len(untagged_frame), untagged_frame)

                    elif venit in Trunk_Ports and plecat in Trunk_Ports:
                        print(f"Trunk - Trunk")
                        # print(f"Il las asa 2")
                        send_to_link(out_interface, length, data)

                    print(f"Forwarded unicast frame {src_mac} -> {dest_mac} via port {out_interface}")
            else:
                # nu cunoaștem destinația, facem flooding
                for out_interface in range(num_interfaces):
                    if out_interface != interface:

                        # send_to_link(out_interface, length, data)
                        # continue

                        venit = get_interface_name(interface)
                        plecat = get_interface_name(out_interface)

                        if venit not in Trunk_Ports and plecat not in Trunk_Ports:
                            print(f"Access - Access")
                            out_vlan = VLAN_Config.get(plecat, -1)
                            in_vlan = VLAN_Config.get(venit, -1)
                            # print(f"Out vlan 3: {out_vlan}")
                            # print(f"In vlan 3: {in_vlan}")
                            suma_buna = calc_suma(dest_mac)
                            suma_pachet = (vlan_tci >> 12) & 0xF
                            if in_vlan != out_vlan:
                                continue
                            # print(f"Il las asa 3")
                            send_to_link(out_interface, length, data)

                        elif venit not in Trunk_Ports and plecat in Trunk_Ports:
                            print(f"Access - Trunk")
                            in_vlan = VLAN_Config.get(venit, -1)
                            # print(f"In vlan 4: {in_vlan}")
                            tagged_frame = data[0:12] + create_vlan_tag(calc_suma(src_mac), in_vlan) + data[12:]
                            # print(f"Il trimit cu tag ca nu avea 2")
                            send_to_link(out_interface, len(tagged_frame), tagged_frame)

                        elif venit in Trunk_Ports and plecat not in Trunk_Ports:
                            print(f"Trunk - Access")
                            out_vlan = VLAN_Config.get(plecat, -1)
                            # print(f"Out vlan 4: {out_vlan}")
                            suma_buna = calc_suma(dest_mac)
                            suma_pachet = (vlan_tci >> 12) & 0xF
                            if out_vlan != vlan_id:
                                continue
                            untagged_frame = data[0:12] + data[16:]
                            # print(f"Ii iau tagu ca se duce pe access 2")
                            send_to_link(out_interface, len(untagged_frame), untagged_frame)

                        elif venit in Trunk_Ports and plecat in Trunk_Ports:
                            print(f"Trunk - Trunk")
                            # print(f"Il las asa 4")
                            send_to_link(out_interface, length, data)

                        print(f"Flooded unknown unicast {dest_mac} on port {out_interface}")
        else:
            # broadcast sau multicast → flooding pe toate porturile
            for o in range(num_interfaces):
                if o != interface:
                    send_to_link(o, length, data)
                    print(f"Broadcast/multicast frame {src_mac}->{dest_mac} via port {o}")

        # send_to_link(i, length, data)

if __name__ == "__main__":
    main()
