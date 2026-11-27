R = {
 'seq':   ('SE Queensland', 'QLD', 'AU-QLD', 'BRI GOL IPS LOV LOG MRB RED SCE SOM SUN'),
 'wettropics': ('Wet Tropics & Cairns', 'QLD', 'AU-QLD', 'CAI CAS TAB HIN TOW'),
 'outbackqld': ('Outback Queensland', 'QLD', 'AU-QLD', 'LON WIN BCL MOU CLO BAR DIA QUI MUR'),
 'sydney': ('Sydney & Central Coast', 'NSW', 'AU-NSW', 'SYD NOR WRG MAN PIT HOR KRG RYD PRM BLK PEN LIV CMD CAM SUT RAN WAV CAN FAI THE HAW BLU GOS WYO'),
 'northcoast': ('NSW North Coast', 'NSW', 'AU-NSW', 'TWE BYR BLL LIS RIC CLA COF BEL NAM KEM PMH'),
 'canberra': ('Canberra & Southern Highlands', 'ACT', None, 'AU-ACT AU-NSW-QUE AU-NSW-PAL AU-NSW-YAS AU-NSW-WIN AU-NSW-GOU'),
 'inlandnsw': ('Inland NSW', 'NSW', 'AU-NSW', 'DUB ORA BAT WAG GRI TAM MOR BRO NRB PAR FOR HAY DEN'),
 'melbourne': ('Melbourne & Port Phillip', 'VIC', 'AU-VIC', 'MEL POR YAR BOR BAN DAR MOR MBY HOB WYN BRI HUM WHI NIL MAN WHO MON KNO MAR YRA CAS FRA KIN BAY GEI GDA MPE CAR MLT STO MVA GGE'),
 'regionalvic': ('Regional Victoria', 'VIC', 'AU-VIC', 'EAS SGI BAS WEL LAT ALP GLG MIL GBE BAL NOR SGR COL MOY WAR SWA HOR WAN'),
 'tas': ('Tasmania', 'TAS', None, 'AU-TAS'),
 'adelaide': ('Adelaide & surrounds', 'SA', 'AU-SA', 'ADL ADH BUR CHA HOL MAR MIT NPS ONK PAD PLA PRO SAL TEA UNL WAL WES CAM MTB GAW ALE YAN VIC'),
 'outbacksa': ('Outback SA', 'SA', 'AU-SA', 'FLI COO ROX PAU UNI ANA MAT CED WHY'),
 'perth': ('Perth & South-West', 'WA', 'AU-WA', 'PER STI WAN JPP SWA CAN MEL COC FRE ROC KWI ARM GOS KAL MUN BAY BAS SOU VPA VIN CAM MED BEL SUB MND BUS AUG BUN ALB DEN'),
 'kimberley': ('Kimberley & Pilbara', 'WA', 'AU-WA', 'BRM DER HAL WYN ROE POR EPI ASH EXM'),
 'topend': ('Top End', 'NT', 'AU-NT', 'DAR PAL LIT COO WES KAT TIW BEL WAG'),
 'redcentre': ('Red Centre', 'NT', 'AU-NT', 'ALI YUL MAC CEN BAR'),
}
def areas(k):
    name,st,pre,codes=R[k]
    return [c if c.startswith('AU-') else f'{pre}-{c}' for c in codes.split()]
def days(k):
    return {'tas':(1,8,15,22),'wettropics':(1,15)}.get(k,(15,))
