import asyncio
from pysnmp.hlapi.v3arch.asyncio import *

# Completely updated array matching your 61 unique datacenter infrastructure assets
DEVICES = [
    # Cisco Nexus C93180 Top-of-Rack Switches (20 Devices)
    "tora01a", "tora01b", "tora02a", "tora02b", "tora03a", "tora03b", "tora04a", "tora04b", "tora05a", "tora05b",
    "torb01a", "torb01b", "torb02a", "torb02b", "torb03a", "torb03b", "torb04a", "torb04b", "torb05a", "torb05b",
    # Dell PowerEdge R670 Compute Nodes (12 Devices - Expanded)
    "computenode01", "computenode02", "computenode03", "computenode04", 
    "computenode05", "computenode06", "computenode07", "computenode08",
    "computenode09", "computenode10", "computenode11", "computenode12",
    # Dell PowerEdge R770 Server Infrastructure Tier (19 Devices - Expanded)
    "virtcluster01", "virtcluster02", "virtcluster03", "virtcluster04", 
    "virtcluster05", "virtcluster06", "virtcluster07", "virtcluster08",
    "virtcluster09", "virtcluster10", "virtcluster11",
    "dbserver01", "dbserver02", 
    "appserver01", "appserver02",
    "kubenode01", "kubenode02", "kubenode03", 
    "backupserver01", "monserver01", "mgmtserver01",
    # Dell PowerEdge XE9680 GPU-Dense AI Nodes (2 Devices)
    "ainode01", "ainode02",
    # Storage Infrastructure (PowerStore Elite & Brocade FC Fabrics) (4 Devices)
    "sancontrollera", "sancontrollerb", "sanswitcha", "sanswitchb",
    # Dell PowerSwitch Z-Series Core Backbones (2 Devices)
    "coreswitch01", "coreswitch02"
]

async def query_device(device_name, transport):
    community_string = f"DemoColo-01/{device_name}"
    
    # Standard base metadata profiles
    target_oids = [
        '1.3.6.1.2.1.1.1.0',  # sysDescr
        '1.3.6.1.2.1.1.5.0',  # sysName
    ]
    
    # Direct targeted serial OID matching based on device layout architecture names
    if "tor" in device_name:
        target_oids.append('1.3.6.1.4.1.9.9.92.1.1.1.1.2.1')  # Cisco Nexus Serial
    elif any(x in device_name for x in ["computenode", "virt", "db", "app", "kube", "server", "ainode"]):
        target_oids.append('1.3.6.1.4.1.674.10892.5.4.300.10.1.8.1')  # Dell Server Service Tag
    elif "sancontroller" in device_name:
        target_oids.append('1.3.6.1.4.1.674.11000.1.3.1.1.0')  # PowerStore Controller Serial
    elif "sanswitch" in device_name:
        target_oids.append('1.3.6.1.4.1.1588.2.1.1.1.3.0')  # Brocade FC Fabric Serial
    elif "coreswitch" in device_name:
        target_oids.append('1.3.6.1.4.1.6027.3.1.1.1.3.0')  # Dell Core PowerSwitch Serial

    try:
        # Group target indicators into ObjectType references
        object_types = [ObjectType(ObjectIdentity(oid)) for oid in target_oids]
        
        # Execute asynchronous targeted polling request
        errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
            SnmpEngine(),
            CommunityData(community_string),
            transport,
            ContextData(),
            *object_types
        )
        
        if errorIndication or errorStatus:
            return [device_name, "Offline", "Offline", "Communication Failure"]
            
        sys_descr, sys_name, serial = "N/A", "N/A", "N/A"
        
        # Pull positional index string metrics out of response binding arrays cleanly
        if len(varBinds) >= 1:
            sys_descr = varBinds[0][1].prettyPrint()
        if len(varBinds) >= 2:
            sys_name = varBinds[1][1].prettyPrint()
        if len(varBinds) == 3:
            serial = varBinds[2][1].prettyPrint()
            
        return [device_name, sys_name, serial, sys_descr]
        
    except Exception as e:
        return [device_name, "Error", "Error", str(e)]

async def main():
    # Bind network channel to local Snmpsim responder UDP loopback listener port
    transport = await UdpTransportTarget.create(('127.0.0.1', 1161))
    
    print(f"\nScanning 'DemoColo-01' environment... Gathering telemetry across 61 unique devices...\n")
    print(f"{'DEVICE CONTEXT':<20} | {'HOSTNAME':<25} | {'SERIAL / TAG':<18} | {'HARDWARE DESCRIPTION'}")
    print("-" * 115)
    
    # Process all 61 tasks concurrently over asynchronous queue workers
    tasks = [query_device(dev, transport) for dev in DEVICES]
    results = await asyncio.gather(*tasks)
    
    # Output rows cleanly into a unified terminal network inventory layout map
    for row in results:
        print(f"{row[0]:<20} | {row[1]:<25} | {row[2]:<18} | {row[3]}")

if __name__ == '__main__':
    asyncio.run(main())
