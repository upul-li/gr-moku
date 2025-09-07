#!/usr/bin/env python
# -*- coding: utf-8 -*-
# 
# moku_controller.py
# Written by: Upul Bulathsinhala  
# Copyright 2025 Liquid Instruments.
#
# SPDX-License-Identifier: GPL-3.0-or-later
#

from moku.exceptions import StreamException
from moku.instruments import LockInAmp
from gnuradio import gr
import numpy as np
from threading import Thread
import socket
import time
import traceback

class moku_controller(gr.sync_block):
    """
    docstring for block moku_controller
    """

    def __init__(self, moku_ip, chnl_freq, chnl_bw, duration, dest_ip, dest_port, stream_id, max_samples):
        gr.sync_block.__init__(self,
            name="moku_controller",
            in_sig=None,
            out_sig=None)
        self.moku_ip = moku_ip
        self.chnl_freq = chnl_freq
        self.chnl_bw = chnl_bw
        self.duration = duration
        self.dest_ip = dest_ip
        self.dest_port = dest_port
        self.stream_id = stream_id
        self.max_samples = max_samples
        self.pkt_count = 0
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   
        self.run_thread = True
        self.thread = Thread(target=self.stream)
        self.thread.start()

    def __del__(self):
        self.run_thread = False
        self.thread.join()
        self.udp_socket.close()

    def stream(self):
        try:
            self.instrument = LockInAmp(self.moku_ip, force_connect=True)
            self.instrument.set_frontend(1, coupling='AC', impedance='50Ohm',
                    attenuation='0dB')
            self.instrument.set_frontend(2, coupling='AC', impedance='50Ohm',
                    attenuation='0dB')
            self.instrument.set_demodulation('Internal', frequency=self.chnl_freq, phase=0)
            self.instrument.set_filter(200e3, slope='Slope24dB')
            self.instrument.set_outputs('X', 'Y')
            self.instrument.set_gain(72,72)
            self.instrument.set_monitor(1, 'MainOutput')
            self.instrument.set_monitor(2, 'AuxOutput')
            self.instrument.set_trigger(type='Edge', source='ProbeA', level=0)
            self.instrument.set_timebase(-1e-3, 1e-3)
            self.instrument.start_streaming(duration=self.duration, rate=self.chnl_bw)
            print("Start streaming...")
            while self.run_thread:
                data = self.instrument.get_stream_data()
                if data:
                    self.send_data(data['ch1'], data['ch2'])
        except (StreamException,KeyboardInterrupt) as e1: 
            print(f'{e1}')
        except Exception as e2:           
            print(f'Exception occurred: {e2}')
            print(traceback.format_exc())
        finally:
            self.instrument.stop_streaming()
            self.instrument.relinquish_ownership()
    
    def send_data(self, dataI, dataQ):
        for i in range(0, len(dataI), self.max_samples):
            self.send_difi(dataI[i:i+self.max_samples], dataQ[i:i+self.max_samples])

    def send_difi(self, dataI, dataQ):
        # 1st 16 bits of header in hex
        pkt_type = 1
        clsid = "1" # 1 bit
        ti = "0" # 1 bits
        vitai = "0" # 1 bit
        vitast = "0" # 1 bit
        tsi = "01" # 2 bits
        tsf = "10" # 2 bits
        packetchunk = int(clsid + ti + vitai + vitast + tsi + tsf, 2)
        seqnum = self.pkt_count % 16
        difi_packet = bytearray.fromhex(f"{pkt_type:01x}{packetchunk:02x}{seqnum:01x}")

        # 2nd 16 bits of header in hex
        difi_packet.extend(bytearray.fromhex(f"{(len(dataI)+7):04x}"))
                                        # number of samples + 7 for the header            
        difi_packet.extend(self.stream_id.to_bytes(4, 'big')) # add stream id      
        difi_packet.extend(bytearray.fromhex("006A621E")) # XX:006A621E  
                                                        # XX:OUI for Vita       
        difi_packet.extend(bytearray.fromhex("00000000")) # Info Class Code, 
                                                        # Packet Class Code 
                                                        # #icc=0x0000,pcc=0x0000

        # Insert time stamp
        current_time = time.time()
        integer_part = int(current_time)
        fractional_part = int((current_time - integer_part) * (2**32))
        difi_packet.extend(bytearray.fromhex(f"{integer_part:08x}{fractional_part:08x}"))

        # Insert data
        for i, q in zip(dataI, dataQ):
            difi_packet.extend(bytearray(np.float16([i, q])))

        # Print packet information and send
        # length = len(difi_packet)
        # print(f'Length of this bytes object is {length} bytes and {length/4} 32 bit words')
        self.udp_socket.sendto(difi_packet, (self.dest_ip, self.dest_port))
        self.pkt_count = self.pkt_count % 32 + 1
    
    def set_chnl_freq(self, chnl_freq):
        print(f'Setting channel frequency to {chnl_freq} Hz')
        self.run_thread = False
        self.thread.join()
        self.chnl_freq = chnl_freq
        self.run_thread = True
        self.thread = Thread(target=self.stream)
        self.thread.start()

    # def work(self, input_items, output_items):
    #     return 0