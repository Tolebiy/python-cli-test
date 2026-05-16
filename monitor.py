import os
import asyncio
from pysnmp.hlapi.asyncio import *

HOST, COMP = '127.0.0.1', 'public'
engine = SnmpEngine()

async def walk(oid):
    res = {}
    tr = await UdpTransportTarget.create((HOST, 161))
    cmd = walk_cmd(engine, CommunityData(COMP), tr, ContextData(), ObjectType(ObjectIdentity(oid)))
    async for err, stat, idx, varBinds in cmd:
        if err or stat: break
        for o, val in varBinds:
            if not str(o).startswith(oid): return res
            res[o.asTuple()[-1]] = val.prettyPrint()
    return res

async def get_data():
    n = await walk('1.3.6.1.2.1.2.2.1.2')     
    s = await walk('1.3.6.1.2.1.2.2.1.8')  
    rx = await walk('1.3.6.1.2.1.2.2.1.10') 
    tx = await walk('1.3.6.1.2.1.2.2.1.16') 
    return {i: {'name': n[i], 'st': 'UP' if s.get(i) == '1' else 'DOWN', 'rx': int(rx.get(i, 0)), 'tx': int(tx.get(i, 0))} for i in n}

async def main():
    old = await get_data()
    await asyncio.sleep(1)
    while True:
        new = await get_data()
        os.system('clear')  
        for i in new:
            if i not in old: continue
            rx_spd = ((new[i]['rx'] - old[i]['rx']) * 8) / 1024
            tx_spd = ((new[i]['tx'] - old[i]['tx']) * 8) / 1024
            if rx_spd < 0: rx_spd += 33554432
            if tx_spd < 0: tx_spd += 33554432
            print(f"{new[i]['name']}: {new[i]['st']} | Rx: {rx_spd:.1f} Kbps | Tx: {tx_spd:.1f} Kbps")
        old = new
        await asyncio.sleep(1)

try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
