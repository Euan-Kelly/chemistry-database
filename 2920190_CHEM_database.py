#imports
import sys
import sqlite3
from rdkit import Chem
from rdkit.Chem import Descriptors
from rdkit.Chem import Draw
import io
from rdkit.Chem.FilterCatalog import FilterCatalog, FilterCatalogParams




db="Chem.db"

con = sqlite3.connect(db)
cur = con.cursor()

# Create the table with the correct names
cur.execute("""
CREATE TABLE IF NOT EXISTS Molecule (
    Molecule_ID INT,
    Molecule_Name VARCHAR(225) NOT NULL,
    Mol_Weight DEC,
    LogP DEC,
    LogD DEC,
    PSA DEC,
    H_bond_doners INT,
    H_bond_Acceptors INT,
    Rotatable_bonds INT,
    Formula VARCHAR(225),
    Smile VARCHAR(225),
    ring_count INT,
    fused_aromatic_rings INT,
    Image BLOB ,
    PRIMARY KEY (Molecule_ID)
)
""")

con.commit()
con.close()

#load the DB
con = sqlite3.connect(db)
cur = con.cursor()
count=0

#use RDkit to acess further info on the compounds to  be assigned into the DB
suppl = Chem.SDMolSupplier(R"C:\Users\2920190K\Documents\Chem_database\technical_assignment\Molecules14.sdf")
for mol in suppl:
    count=count+1
    molwt=Descriptors.MolWt(mol)
    molwt=round(molwt,3)
    print(molwt)
    HBA = Descriptors.NOCount(mol)
    print(HBA)
    HBD = Descriptors.NHOHCount(mol)
    print(HBD)
    LogP = Descriptors.MolLogP(mol)
    LogP = round(LogP,2)
    print(LogP)
    rotbomds = Descriptors.NumRotatableBonds(mol)
    print(rotbomds)
    Smiles=Chem.MolToSmiles(mol)
    print(Smiles)
    name =(mol.GetProp('_Name')) #correct name
    if name=="":
        name="NULL"
    print(name)
    ringcount= Descriptors.RingCount(mol)
    print(f"ringcount: {ringcount}")
    fused_rings= Descriptors.NumAromaticRings(mol)
    print(f"fused_rings: {fused_rings}")
    img= Draw.MolToImage(mol)
    img_byte= io.BytesIO()
    img.save(img_byte, format= 'png')
    img_byte.seek(0)
    image_data = img_byte.read()
    print(img)

    psa = Descriptors.TPSA(mol)
    psa=round(psa,2)
    print(f"PSA: {psa}")

    logD = (mol.GetProp('LogD')) #correct name
    print(f"LogD: {logD}")

    formula = Chem.rdMolDescriptors.CalcMolFormula(mol)

    #assign variables into params and insert into DB
    params=(count,name,molwt,LogP,logD, psa, HBD,HBA,rotbomds,formula,Smiles,ringcount,fused_rings, image_data)
    sql_statment=("INSERT INTO Molecule (Molecule_ID, Molecule_Name, Mol_Weight, LogP, LogD, PSA, H_bond_doners, H_bond_Acceptors, Rotatable_bonds, Formula, Smile, ring_count,fused_aromatic_rings, Image) VALUES (?,?,?,?,?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
    cur.execute(sql_statment,params)
    
    
    
con.commit()
con.close()

