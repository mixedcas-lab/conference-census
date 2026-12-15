#!/usr/bin/env python3
"""Merge data/src/*.csv into data/conferences.json (standard library only).

Sources: census.csv (circuits/EDA/architecture list shared with the Census sites),
acm_ai.csv, ieee.csv, extra.csv (hand additions). Edit the CSVs, then run this script.
"""
import csv, json, os, re, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'data', 'src')
OUT = os.path.join(HERE, '..', 'data', 'conferences.json')
YEAR = 2027

FIELDS = [  # key, label, colour (light), colour (dark)
    ('circ', 'Circuits · Devices · Test', '#2563eb', '#7ea6ff'),
    ('rf', 'RF · Clocking · Antennas', '#0891b2', '#5fd0e6'),
    ('pwr', 'Power · Energy', '#c2620a', '#f5a95c'),
    ('wl', 'Wireline · Optical', '#7c3aed', '#b69cff'),
    ('eda', 'EDA', '#047857', '#4fd1a5'),
    ('arch', 'Architecture · Accelerators', '#be185d', '#f58bbd'),
    ('comm', 'Communications · Signal', '#0f766e', '#5eead4'),
    ('csys', 'Systems · Networks · Security', '#4338ca', '#a5b4fc'),
    ('ai', 'AI · ML · Vision · NLP', '#dc2626', '#fca5a5'),
    ('dbweb', 'Data · IR · Web', '#4d7c0f', '#bef264'),
    ('hci', 'HCI · Graphics', '#a21caf', '#f0abfc'),
    ('theory', 'Theory · PL · SE', '#57534e', '#d6d3d1'),
    ('robo', 'Robotics · Control · Bio · Instr.', '#c2410c', '#fdba74'),
]
CENSUS_FIELD = {}
for ids, k in [
    ('ISSCC CICC VLSI ESSERC A-SSCC ISCAS ISICAS ISLPED IMW IEDM IRPS', 'circ'),
    ('RFIC IMS IFCS-EFTF', 'rf'), ('APEC ECCE ISPSD COMPEL PwrSoC', 'pwr'),
    ('OFC ECOC DesignCon EPEPS HotI', 'wl'),
    ('DAC ICCAD DATE ASP-DAC ISPD MLCAD ISQED SMACD LAD GLSVLSI', 'eda'),
    ('ISCA MICRO HPCA ASPLOS MLSys AICAS Hot_Chips FPGA COOL_Chips', 'arch')]:
    for i in ids.split():
        CENSUS_FIELD[i.replace('_', ' ')] = k
GROUP = {'sys': 'csys'}

CONTINENTS = ['North America', 'Europe', 'Asia', 'Oceania', 'South America', 'Africa']
CONTINENT_OF = {}
for cont, names in [
    ('North America', 'USA|Canada|Mexico|Panama'),
    ('South America', 'Brazil|Chile|Argentina|Colombia|Peru'),
    ('Europe', 'Greece|Italy|Germany|Ireland|France|Denmark|Spain|Finland|Norway|Austria|UK|Netherlands|Belgium|Switzerland|Sweden|Portugal|Poland|Czech Republic|Hungary|Turkey'),
    ('Asia', 'Japan|China|Korea|Taiwan|Singapore|Thailand|India|Vietnam|Malaysia|Indonesia|UAE|Israel|Qatar'),
    ('Oceania', 'Australia|New Zealand'),
    ('Africa', 'Morocco|Tunisia|Egypt|South Africa|Rwanda|Kenya')]:
    for n in names.split('|'):
        CONTINENT_OF[n] = cont
# venue not announced, but the host region is (e.g. "TBA (Europe)")
TBA_HINTS = {'Europe': 'Europe', 'America': 'North America', 'Vancouver': 'North America'}

NAMES = {
 'ISSCC': 'IEEE International Solid-State Circuits Conference',
 'CICC': 'IEEE Custom Integrated Circuits Conference',
 'VLSI': 'Symposium on VLSI Technology and Circuits',
 'ESSERC': 'European Solid-State Electronics Research Conference',
 'A-SSCC': 'IEEE Asian Solid-State Circuits Conference',
 'ISCAS': 'IEEE International Symposium on Circuits and Systems',
 'ISICAS': 'IEEE International Symposium on Integrated Circuits and Systems',
 'ISLPED': 'ACM/IEEE International Symposium on Low Power Electronics and Design',
 'RFIC': 'IEEE Radio Frequency Integrated Circuits Symposium',
 'IMS': 'IEEE MTT-S International Microwave Symposium',
 'IFCS-EFTF': 'Joint IEEE International Frequency Control Symposium and European Frequency and Time Forum',
 'APEC': 'IEEE Applied Power Electronics Conference and Exposition',
 'ECCE': 'IEEE Energy Conversion Congress and Exposition',
 'ISPSD': 'International Symposium on Power Semiconductor Devices and ICs',
 'COMPEL': 'IEEE Workshop on Control and Modeling for Power Electronics',
 'PwrSoC': 'International Workshop on Power Supply on Chip',
 'OFC': 'Optical Fiber Communication Conference',
 'ECOC': 'European Conference on Optical Communication',
 'DesignCon': 'DesignCon',
 'EPEPS': 'IEEE Conference on Electrical Performance of Electronic Packaging and Systems',
 'HotI': 'IEEE Symposium on High-Performance Interconnects (Hot Interconnects)',
 'DAC': 'Design Automation Conference',
 'ICCAD': 'IEEE/ACM International Conference on Computer-Aided Design',
 'DATE': 'Design, Automation and Test in Europe',
 'ASP-DAC': 'Asia and South Pacific Design Automation Conference',
 'ISPD': 'ACM International Symposium on Physical Design',
 'MLCAD': 'ACM/IEEE Symposium on Machine Learning for CAD',
 'ISQED': 'International Symposium on Quality Electronic Design',
 'SMACD': 'International Conference on Synthesis, Modeling, Analysis and Simulation Methods for Circuit Design',
 'LAD': 'IEEE International Conference on LLM-Aided Design',
 'GLSVLSI': 'ACM Great Lakes Symposium on VLSI',
 'ISCA': 'ACM/IEEE International Symposium on Computer Architecture',
 'MICRO': 'IEEE/ACM International Symposium on Microarchitecture',
 'HPCA': 'IEEE International Symposium on High-Performance Computer Architecture',
 'ASPLOS': 'ACM International Conference on Architectural Support for Programming Languages and Operating Systems',
 'MLSys': 'Conference on Machine Learning and Systems',
 'AICAS': 'IEEE International Conference on Artificial Intelligence Circuits and Systems',
 'Hot Chips': 'Hot Chips: A Symposium on High Performance Chips',
 'FPGA': 'ACM/SIGDA International Symposium on Field-Programmable Gate Arrays',
 'COOL Chips': 'IEEE Symposium on Low-Power and High-Speed Chips and Systems',
 'IMW': 'IEEE International Memory Workshop',
 'IEDM': 'IEEE International Electron Devices Meeting',
 'IRPS': 'IEEE International Reliability Physics Symposium',
 'SIGMOD': 'ACM SIGMOD International Conference on Management of Data',
 'VLDB': 'International Conference on Very Large Data Bases',
 'SIGIR': 'ACM SIGIR Conference on Research and Development in Information Retrieval',
 'KDD': 'ACM SIGKDD Conference on Knowledge Discovery and Data Mining',
 'WWW': 'The ACM Web Conference',
 'CIKM': 'ACM International Conference on Information and Knowledge Management',
 'WSDM': 'ACM International Conference on Web Search and Data Mining',
 'RecSys': 'ACM Conference on Recommender Systems',
 'ACM MM': 'ACM International Conference on Multimedia',
 'ICML': 'International Conference on Machine Learning',
 'NeurIPS': 'Conference on Neural Information Processing Systems',
 'ICLR': 'International Conference on Learning Representations',
 'AAAI': 'AAAI Conference on Artificial Intelligence',
 'IJCAI': 'International Joint Conference on Artificial Intelligence',
 'CVPR': 'IEEE/CVF Conference on Computer Vision and Pattern Recognition',
 'ICCV': 'IEEE/CVF International Conference on Computer Vision',
 'ACL': 'Annual Meeting of the Association for Computational Linguistics',
 'EMNLP': 'Conference on Empirical Methods in Natural Language Processing',
 'CHI': 'ACM CHI Conference on Human Factors in Computing Systems',
 'UIST': 'ACM Symposium on User Interface Software and Technology',
 'CSCW': 'ACM Conference on Computer-Supported Cooperative Work and Social Computing',
 'SIGGRAPH': 'ACM SIGGRAPH',
 'SIGGRAPH Asia': 'ACM SIGGRAPH Asia',
 'SIGCOMM': 'ACM SIGCOMM Conference',
 'MobiCom': 'ACM International Conference on Mobile Computing and Networking',
 'SenSys': 'ACM Conference on Embedded Networked Sensor Systems',
 'NSDI': 'USENIX Symposium on Networked Systems Design and Implementation',
 'OSDI': 'USENIX Symposium on Operating Systems Design and Implementation',
 'SOSP': 'ACM Symposium on Operating Systems Principles',
 'EuroSys': 'European Conference on Computer Systems',
 'SIGMETRICS': 'ACM SIGMETRICS',
 'CCS': 'ACM Conference on Computer and Communications Security',
 'IEEE S&P': 'IEEE Symposium on Security and Privacy',
 'USENIX Security': 'USENIX Security Symposium',
 'STOC': 'ACM Symposium on Theory of Computing',
 'FOCS': 'IEEE Symposium on Foundations of Computer Science',
 'PLDI': 'ACM SIGPLAN Conference on Programming Language Design and Implementation',
 'POPL': 'ACM SIGPLAN Symposium on Principles of Programming Languages',
 'ICSE': 'IEEE/ACM International Conference on Software Engineering',
 'FSE': 'ACM International Conference on the Foundations of Software Engineering',
 'BioCAS': 'IEEE Biomedical Circuits and Systems Conference',
 'MWSCAS': 'IEEE International Midwest Symposium on Circuits and Systems',
 'NEWCAS': 'IEEE International New Circuits and Systems Conference',
 'ICECS': 'IEEE International Conference on Electronics, Circuits and Systems',
 'APCCAS': 'IEEE Asia Pacific Conference on Circuits and Systems',
 'ISVLSI': 'IEEE Computer Society Annual Symposium on VLSI',
 'SOCC': 'IEEE International System-on-Chip Conference',
 'ICCD': 'IEEE International Conference on Computer Design',
 'ITC': 'IEEE International Test Conference',
 'VTS': 'IEEE VLSI Test Symposium',
 'ETS': 'IEEE European Test Symposium',
 'DRC': 'Device Research Conference',
 'ECTC': 'IEEE Electronic Components and Technology Conference',
 'IEEE SENSORS': 'IEEE SENSORS Conference',
 'IUS': 'IEEE International Ultrasonics Symposium',
 'IEEE NANO': 'IEEE International Conference on Nanotechnology',
 'INTERMAG': 'IEEE International Magnetics Conference',
 'EMC+SIPI': 'IEEE International Symposium on EMC + Signal & Power Integrity',
 'AP-S/URSI': 'IEEE International Symposium on Antennas and Propagation and USNC-URSI Radio Science Meeting',
 'ICC': 'IEEE International Conference on Communications',
 'GLOBECOM': 'IEEE Global Communications Conference',
 'INFOCOM': 'IEEE International Conference on Computer Communications',
 'WCNC': 'IEEE Wireless Communications and Networking Conference',
 'VTC-Spring': 'IEEE Vehicular Technology Conference (Spring)',
 'VTC-Fall': 'IEEE Vehicular Technology Conference (Fall)',
 'ICASSP': 'IEEE International Conference on Acoustics, Speech and Signal Processing',
 'ICIP': 'IEEE International Conference on Image Processing',
 'ISIT': 'IEEE International Symposium on Information Theory',
 'ICDE': 'IEEE International Conference on Data Engineering',
 'IPDPS': 'IEEE International Parallel and Distributed Processing Symposium',
 'ICDCS': 'IEEE International Conference on Distributed Computing Systems',
 'SC': 'International Conference for High Performance Computing, Networking, Storage and Analysis',
 'IEEE VR': 'IEEE Conference on Virtual Reality and 3D User Interfaces',
 'IEEE VIS': 'IEEE Visualization and Visual Analytics Conference',
 'QCE': 'IEEE International Conference on Quantum Computing and Engineering',
 'ICRA': 'IEEE International Conference on Robotics and Automation',
 'IROS': 'IEEE/RSJ International Conference on Intelligent Robots and Systems',
 'CDC': 'IEEE Conference on Decision and Control',
 'ACC': 'American Control Conference',
 'PES GM': 'IEEE Power & Energy Society General Meeting',
 'EMBC': 'IEEE Engineering in Medicine and Biology Conference',
 'I2MTC': 'IEEE International Instrumentation and Measurement Technology Conference',
 'ICARA': 'International Conference on Automation, Robotics and Applications',
 'SCA': 'SupercomputingAsia',
 'SSCI': 'IEEE Symposium Series on Computational Intelligence',
 'SISC': 'IEEE Semiconductor Interface Specialists Conference',
 'ICEIC': 'International Conference on Electronics, Information, and Communication',
 'ICOS': 'International Conference on Semiconductors (Institute of Semiconductor Engineers, Korea)',
 'NEPCON Tokyo': 'NEPCON JAPAN Tokyo (electronics manufacturing and packaging show)',
 'NEPCON Osaka': 'NEPCON JAPAN Osaka',
 'NEPCON Autumn': 'NEPCON JAPAN Autumn (Makuhari Messe)',
 'NEPCON Nagoya': 'NEPCON JAPAN Nagoya',
 'CES': 'CES (Consumer Electronics Show)',
}


def load(fn):
    with open(os.path.join(SRC, fn), newline='') as f:
        return list(csv.DictReader(f))


def main():
    out, seen = [], set()
    for fn in ('census.csv', 'acm_ai.csv', 'ieee.csv', 'extra.csv'):
        for r in load(fn):
            cid = r['id'].strip()
            if cid in seen:
                raise SystemExit(f'duplicate id {cid} in {fn}')
            seen.add(cid)
            field = CENSUS_FIELD.get(cid) or GROUP.get(r.get('group', ''), r.get('group', ''))
            if field not in {k for k, *_ in FIELDS}:
                raise SystemExit(f'{cid}: unknown field {field!r}')
            start, end = r['start'].strip(), r['end'].strip()
            for d in (start, end):
                if d:
                    dt.date.fromisoformat(d)
            city = r['city_country'].strip()
            status = 'confirmed' if start else 'tba'
            src = r.get('source_url', '').strip()
            country = '' if (not city or 'TBA' in city.upper()) else re.sub(r'\s*\(.*?\)', '', city.split(',')[-1]).strip()
            if country:
                continent = CONTINENT_OF.get(country)
                if not continent:
                    raise SystemExit(f'{cid}: add {country!r} to CONTINENT_OF')
            else:
                continent = next((c for k, c in TBA_HINTS.items() if k in city), '')
            out.append({
                'id': cid, 'name': NAMES.get(cid, ''), 'field': field,
                'start': start, 'end': end, 'month': int(r['month']),
                'venue': '' if city.upper() == 'TBA' else city,
                'country': country,
                'continent': continent,
                'status': status,
                'url': src if src.startswith('http') else '',
            })
    missing = [c['id'] for c in out if not c['name']]
    if missing:
        raise SystemExit(f'missing full names: {missing}')
    out.sort(key=lambda c: (c['start'] or f"{YEAR}-{c['month']:02d}-99", c['id']))
    data = {
        'year': YEAR,
        'updated': dt.date.today().isoformat(),
        'continents': CONTINENTS,
        'fields': [{'key': k, 'label': l, 'color': c, 'dark': d} for k, l, c, d in FIELDS],
        'conferences': out,
    }
    with open(OUT, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    n = len(out); t = sum(c['status'] == 'tba' for c in out)
    print(f'{n} conferences ({n - t} with dates, {t} TBA) -> {os.path.relpath(OUT)}')


if __name__ == '__main__':
    main()
