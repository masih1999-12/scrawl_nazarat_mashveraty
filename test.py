FILE = 'links.txt'
FILE_MANSOKH = 'links_mansokh.txt'
links = None

with open(FILE, 'r') as f:
    links = f.readlines()
    links = set(links)
    
with open(FILE, 'w') as f:
    for link in links:
        f.writelines(link)