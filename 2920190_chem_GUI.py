# import packages
import tkinter as tk
from tkinter import ttk
from tkinter import *
import sqlite3
from PIL import Image, ImageTk
import io
import csv


root = tk.Tk()
#create widget
root.title("Chemical Molecules")

# Define the Treeview with the columns
table = ttk.Treeview(root, height=10, columns=('Molecule_ID', 'Molecule_Name', 'Mol_Weight', 'LogP', 'LogD', 'PSA', 'H_bond_doners', 'H_bond_Acceptors', 'Rotatable_bonds', 'Formula', 'Smile','ring_count','fused_aromatic_rings'))

style = ttk.Style()
style.configure("Treeview", rowheight=50) 

#column headings not sure they need numbered dosent hurt though
table.heading('#1', text='Molecule_ID', command=lambda: sort_column('Molecule_ID'))
table.heading('#2', text='Molecule_Name', command=lambda: sort_column('Molecule_Name'))
table.heading('#3', text='Mol_Weight', command=lambda: sort_column('Mol_Weight'))
table.heading('#4', text='LogP', command=lambda: sort_column('LogP'))
table.heading('#5', text='LogD', command=lambda: sort_column('LogD'))
table.heading('#6', text='PSA', command=lambda: sort_column('PSA'))
table.heading('#7', text='H_bond_doners', command=lambda: sort_column('H_bond_doners'))
table.heading('#8', text='H_bond_Acceptors', command=lambda: sort_column('H_bond_Acceptors'))
table.heading('#9', text='Rotatable_bonds', command=lambda: sort_column('Rotatable_bonds'))
table.heading('#10', text='Formula', command=lambda: sort_column('Formula'))
table.heading('#11', text='Smile', command=lambda: sort_column('Smile'))
table.heading('#12', text='ring_count', command=lambda: sort_column('ring_count'))
table.heading('#13', text='fused_aromatic_rings', command=lambda: sort_column('fused_aromatic_rings'))

table.heading('#0', text='Picture')
table.column("#0", width=70, anchor="center") 
total_row_count= 0
def page_collect(page, result_len=50):
    global total_row_count  # Ensure we update the global variable
    con = sqlite3.connect(R"C:\Users\2920190K\Documents\Chem_database\Chem.db")
    cursor = con.cursor()

    # Get the total row count
    cursor.execute("""SELECT COUNT(*) FROM Molecule""")
    total_row_count = cursor.fetchone()[0]  # Fetch the count from the result

    # Calculate the offset and get the rows for the current page
    offset = (page - 1) * result_len
    cursor.execute(f"SELECT * FROM Molecule LIMIT {result_len} OFFSET {offset}")
    rows = cursor.fetchall()
    con.close()

    return rows

def update_table(page, result_len=50):
    # Clear the table
    for row in table.get_children():
        table.delete(row)

    #next page
    rows = page_collect(page, result_len)

    # Insert data into Treeview
    for i, row in enumerate(rows):
        data = list(row[:-1])  # Extract all columns except the image column 
        image_data = row[-1]  # Get the image data from the last column 

        # Image handling for database BLOB data
        # all taken from stack overflow
        if image_data:
            img = Image.open(io.BytesIO(image_data))  # Convert binary data to an image
            img.thumbnail((50, 50))  # Resize image to fit in Treeview
            img_tk = ImageTk.PhotoImage(img)  # Convert to Tkinter-compatible image
            
            # Store the reference to the image to avoid garbage collection
            image_references.append(img_tk)
        

        tag = 'evenrow' if i % 2 == 0 else 'oddrow'  # Alternate row color

        #insert data to table
        table.insert(parent="", index=tk.END, image=img_tk, values=data, tags=(tag,))


#Add tags for row colors
table.tag_configure('evenrow', background='#f0f0f0')  
table.tag_configure('oddrow', background='#ffffff')   
table.tag_configure('RO5_colour', background='#dda0dd') 
table.tag_configure('Frag_colour', background='#19f246') # poor choice for colour blind
table.tag_configure('LL_colour', background='#bb481e') # poor choice for colour blind
table.tag_configure('Bio_colour', background='#a993f5') 

root.configure(background='#1ebb96')

# Connect to SQLite and fetch data
rows = page_collect(1)


# image store
image_references = []

# Insert data into Treeview
for i, row in enumerate(rows):
    data = list(row[:-1])  # Extract all columns except the image column 
    image_data = row[-1]  # Get the image data from the last column 

    # Image handling for database BLOB data
    # all taken from stack overflow
    if image_data:
        img = Image.open(io.BytesIO(image_data))  # Convert binary data to an image
        img.thumbnail((50, 50))  # Resize image to fit in Treeview
        img_tk = ImageTk.PhotoImage(img)  # Convert to Tkinter-compatible image
        
        # Store the reference to the image to avoid garbage collection
        image_references.append(img_tk)
    

    tag = 'evenrow' if i % 2 == 0 else 'oddrow'  # Alternate row color

    #insert data to table
    table.insert(parent="", index=tk.END, image=img_tk, values=data, tags=(tag,))



# vertical scrollbar
vsb = ttk.Scrollbar(root, orient="vertical", command=table.yview)
vsb.pack(side='right', fill='y')
table.configure(yscrollcommand=vsb.set)

# horizontal scrollbar
hsb = ttk.Scrollbar(root, orient="horizontal", command=table.xview)
hsb.pack(side='bottom', fill='x')
table.configure(xscrollcommand=hsb.set)

# Pack the Treeview
table.pack(expand=True)

def clear_enrtys():
    max_mol_weight_entry.delete(0,tk.END)
    LogP_entry.delete(0,tk.END)
    LogD_entry.delete(0,tk.END)
    PSA_entry.delete(0,tk.END)
    HBA_entry.delete(0,tk.END)
    HBD_entry.delete(0,tk.END)
    rotatablebonds_entry.delete(0,tk.END)
    Ringcount_entry.delete(0,tk.END)
    fused_rings__entry.delete(0,tk.END)

# rule of 5 Highlighting Function
def highlight_ro5():
    # Get all rows in current viewed list
    visible_rows = table.get_children()

    # Define the conditions for highlighting
    for row_id in visible_rows:
        row = table.item(row_id)['values']  # Get the data for the row
        
        # ensure the values are correct type (seems to have fixed issue)
        try:
            mol_weight = float(row[2])  
            LogP = float(row[3])        
            HBA = int(row[7])           
            HBD = int(row[6])           
        except ValueError as e:
            print(f"Error converting value: {e}")
            continue

        #rule conditions
        conditions = [mol_weight <= 500, HBA <= 10, HBD <= 5, LogP <= 5]

        if conditions.count(True) >= 3:
            # Apply the tag to highlight the row
            table.item(row_id, tags=('RO5_colour',))

    # Reset filter entry fields (if necessary)
    clear_enrtys()

    max_mol_weight_entry.insert(0, "<= 500")
    LogP_entry.insert(0, "<= 5")
    HBA_entry.insert(0, "<= 10")
    HBD_entry.insert(0, "<= 5")


def highlight_frag():
    # Get all rows in current viewed list
    visible_rows = table.get_children()

    # Define the conditions for highlighting
    for row_id in visible_rows:
        row = table.item(row_id)['values']  
        
        # ensure the values are correct type (seems to have fixed issue)
        try:
            mol_weight = float(row[2])  
            HBA = int(row[7])           
            HBD = int(row[6])           
        except ValueError as e:
            print(f"Error converting value: {e}")
            continue

        #rule conditions
        FRAGconditions = [mol_weight >=275 and mol_weight<= 325, HBA <= 3, HBD <= 3]

        if FRAGconditions.count(True) >= 3:
            table.item(row_id, tags=('Frag_colour',))
 
    #clear table
    clear_enrtys()
    max_mol_weight_entry.insert(0, "BETWEEN 275 AND 325")
    HBA_entry.insert(0,"<= 3")
    HBD_entry.insert(0,"<= 3")

def highlight_LL():
    # Get all rows in current viewed list
    visible_rows = table.get_children()

    # Define the conditions for highlighting
    for row_id in visible_rows:
        row = table.item(row_id)['values']  
        
        # ensure the values are correct type (seems to have fixed issue)
        try:
            mol_weight = float(row[2])  
            LogD = float(row[4])        
            Rota_bonds = float(row[8])  
            rings = int(row[11])       
            HBA = int(row[7])           
            HBD = int(row[6])           
        except ValueError as e:
            print(f"Error converting value: {e}")
            continue

        #rule conditions
        conditions = [mol_weight <= 450, HBA <= 8, HBD <= 5, LogD >=-4 and LogD <=4,Rota_bonds <=10, rings<=4]

        if conditions.count(True) >= 5:
            table.item(row_id, tags=('LL_colour',))

    #clear table
    clear_enrtys()
            
    max_mol_weight_entry.insert(0, "<= 450")
    LogD_entry.insert(0,"BETWEEN -4 AND 4")
    HBA_entry.insert(0,"<= 8")
    HBD_entry.insert(0,"<= 5")
    rotatablebonds_entry.insert(0,"<=10")
    Ringcount_entry.insert(0,"<=4")

def highlight_Bioavalibility():
    # Get all rows in current viewed list
    visible_rows = table.get_children()

    # Define the conditions for highlighting
    for row_id in visible_rows:
        row = table.item(row_id)['values']  
        
        # ensure the values are correct type (seems to have fixed issue)
        try:
            mol_weight = float(row[2])  
            LogP = float(row[3])        
            PSA = float(row[5])         
            Rota_bonds = float(row[8])  
            fused_rings = int(row[12]) 
            HBA = int(row[7])           
            HBD = int(row[6])           
        except ValueError as e:
            print(f"Error converting value: {e}")
            continue

        #rule conditions
        conditions = [mol_weight <= 500, LogP <=5,PSA<=200, HBA <= 10, HBD <= 5, Rota_bonds <=10, fused_rings <=5]

        if conditions.count(True) >= 6:
            table.item(row_id, tags=('Bio_colour',))

    #clear table
    clear_enrtys()
            
    max_mol_weight_entry.insert(0, "<= 450")
    LogP_entry.insert(0,"<=5")
    HBD_entry.insert(0,"<= 5")
    HBA_entry.insert(0,"<= 10")
    rotatablebonds_entry.insert(0,"<=10")
    PSA_entry.insert(0, "<=200")
    fused_rings__entry.insert(0,"<=5")

def reset_rows():
    # Get all rowsin current viewed list
    rows_in_table = table.get_children()

    # Loop through the rows in the table 
    for i, row_id in enumerate(rows_in_table):
        # Alternate row color
        tag = 'evenrow' if i % 2 == 0 else 'oddrow'
        
        # Apply the tag to the row in the table
        table.item(row_id, tags=tag)

    # Clear the filter entries
    clear_enrtys()

#used to save states of coloumns
sort_orders = {col: True for col in table["columns"]} 

def sort_column(colunm):
    index = table["columns"].index(colunm)

    sort_orders[colunm] = not sort_orders[colunm] 

    # Get all rows and their values (not just row IDs)
    rows = []
    for row_id in table.get_children():
        row_data = table.item(row_id)['values']  # Get row data
        rows.append((row_id, row_data))  # Store row ID and corresponding data

    ####taken from chat GPT to fix the reverse sorting failing  # Define a safe sort key function that handles both numeric and string values
    def safe_sort_key(row):
        value = row[1][index]  # Get the value to be sorted (column data)
        
        # Try to convert to float, if it fails, keep as string
        try:
            return float(value)
        except ValueError:
            return str(value)

    # Sort rows by the chosen column index and sort order
    rows_sorted = sorted(rows, key=safe_sort_key, reverse=not sort_orders[colunm])

    # Clear table
    for row_id in table.get_children():
        table.delete(row_id)
    
    # Insert the sorted rows back into the table
    for i, (row_id, row_data) in enumerate(rows_sorted):
        # Extract image data if needed (assuming image is in the last column)
        image_data = row_data[-1]

        # Ensure image_data is bytes, not a list
        if isinstance(image_data, list):
            image_data = image_data[0]  #was not finding image until this was implemented possibly stops it recognizing as image file

        # Now safely load the image if it's a bytes-like object
        if isinstance(image_data, (bytes, bytearray)):
            img = Image.open(io.BytesIO(image_data))
            img.thumbnail((50, 50))
            img_tk = ImageTk.PhotoImage(img)

            image_references.append(img_tk)
        else:
            img_tk = None  # If no valid image data, set to None

        tag = 'evenrow' if i % 2 == 0 else 'oddrow'  # Alternate row color
        table.insert(parent='', index=i, iid=row_id, values=row_data[:-1] + [img_tk], tags=(tag,))

#function to export the selected record in file
def export_record():
    selected_item = table.selection()[0]  
    record = table.item(selected_item, 'values')  
    
    with open('exported_record.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(table['columns'])  
        writer.writerow(record)  

#function to export all records in tree open in GUI
def export_all_record():
        
    with open('bulk_exported_record.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(table['columns'])  
        for record in table.get_children():
            insert_item = table.item(record, 'values')  
            writer.writerow(insert_item)  

# Creating a frame to hold the buttons
button_frame = tk.Frame(root, background='#1ebb96')  
button_frame.pack(pady=20)

highlight_button = tk.Button(button_frame, text="Rule of 5", command=highlight_ro5 , background="#dda0dd")
highlight_button.pack(side="left",pady=10, anchor="s")  

frag_Button = tk.Button(button_frame, text="fragment", command=highlight_frag, background="#19f246")
frag_Button.pack(side="left",pady=10, anchor="s" )  

LL_Button = tk.Button(button_frame, text="Lead Likness", command=highlight_LL, background="#bb481e")
LL_Button.pack(side="left",pady=10, anchor="s" )  

BIO_Button = tk.Button(button_frame, text="bio avalibility", command=highlight_Bioavalibility, background="#a993f5")
BIO_Button.pack(side="left",pady=10, anchor="s" )  

reset_button = tk.Button(button_frame, text="Reset", command=reset_rows)
reset_button.pack(side="left", pady=10, anchor="s" ) 

export_button = tk.Button(button_frame, text="Export record", command=export_record)
export_button.pack(side="left", pady=10, anchor="s")

export_button = tk.Button(button_frame, text="Export all records", command=export_all_record)
export_button.pack(side="left", pady=10, anchor="s")

# Creating a frame to hold the entryboxes and labels
label_frame = tk.Frame(root, background='#1ebb96')  
label_frame.pack(pady=5)

# Use grid to position labels and entry boxes
max_mol_weight_label = tk.Label(label_frame, text="Mol Weight")
max_mol_weight_label.grid(row=0, column=0, pady=5, sticky="w")

LogP_label = tk.Label(label_frame, text="LogP")
LogP_label.grid(row=0, column=1, pady=5, sticky="w")

LogD_label = tk.Label(label_frame, text="LogD")
LogD_label.grid(row=0, column=2, pady=5, sticky="w")

PSA_label = tk.Label(label_frame, text="PSA")
PSA_label.grid(row=0, column=3, pady=5, sticky="w")

HBA_label = tk.Label(label_frame, text="Hydrogen Bond Acceptors")
HBA_label.grid(row=0, column=4, pady=5, sticky="w")

HBD_label = tk.Label(label_frame, text="Hydrogen Bond Donor")
HBD_label.grid(row=0, column=5, pady=5, sticky="w")

rotatablebonds_label = tk.Label(label_frame, text="rotatable bonds")
rotatablebonds_label.grid(row=0, column=6, pady=5, sticky="w")

ring_count_label = tk.Label(label_frame, text="ring_count")
ring_count_label.grid(row=0, column=7, pady=5, sticky="w")

fused_rings_label = tk.Label(label_frame, text="fused_rings_count")
fused_rings_label.grid(row=0, column=8, pady=5, sticky="w")

#entry variables
max_mol_weight_input = tk.StringVar()
min_mol_weight_input = tk.StringVar()
LogP_input = tk.StringVar()
LogD_input = tk.StringVar()
psa_input = tk.StringVar()
HBA_input = tk.StringVar()
HBD_input = tk.StringVar()
rotatablebonds_input = tk.StringVar()
ring_count_input = tk.StringVar()
fused_rings_input = tk.StringVar()
Conditions_required = tk.StringVar()

#entry boxes placed below labels
max_mol_weight_entry = tk.Entry(label_frame, textvariable=max_mol_weight_input)
max_mol_weight_entry.grid(row=1, column=0, pady=5)

LogP_entry = tk.Entry(label_frame, textvariable=LogP_input)
LogP_entry.grid(row=1, column=1, pady=5)

LogD_entry = tk.Entry(label_frame, textvariable=LogD_input)
LogD_entry.grid(row=1, column=2, pady=5)

PSA_entry = tk.Entry(label_frame, textvariable=psa_input)
PSA_entry.grid(row=1, column=3, pady=5)

HBA_entry = tk.Entry(label_frame, textvariable=HBA_input)
HBA_entry.grid(row=1, column=4, pady=5)

HBD_entry = tk.Entry(label_frame, textvariable=HBD_input)
HBD_entry.grid(row=1, column=5, pady=5)

rotatablebonds_entry = tk.Entry(label_frame, textvariable=rotatablebonds_input)
rotatablebonds_entry.grid(row=1, column=6, pady=5)

Ringcount_entry = tk.Entry(label_frame, textvariable=ring_count_input)
Ringcount_entry.grid(row=1, column=7, pady=5)

fused_rings__entry = tk.Entry(label_frame, textvariable=fused_rings_input)
fused_rings__entry.grid(row=1, column=8, pady=5)

#function to update filtered rows
def update_table(filtered_results):
    # Clear the table
    for row in table.get_children():
        table.delete(row)
    
    #insert filtered results
    filtered_results_sorted = sorted(filtered_results, key=lambda x: x[0])  
    for i, row in enumerate(filtered_results_sorted):
        data = list(row[:-1])  
        
        image_data = row[-1]
        
        img = Image.open(io.BytesIO(image_data))  
        img.thumbnail((50,50)) 
        img_tk = ImageTk.PhotoImage(img)  # Convert to Tkinter-compatible image

        image_references.append(img_tk)

        tag = 'evenrow' if i % 2 == 0 else 'oddrow'  # Alternate row color
        table.insert(parent="", index=tk.END, image=img_tk, values=data, tags=(tag,))# works here sort just dosen't
    # updates the counter label
    current_Rows_label.config(text=f"current rows: {len(table.get_children())}")


def build_query(filter_params):
    base_query = "SELECT * FROM Molecule WHERE 1 = 1"
    conditions = []

    for column, content in filter_params.items():
        if content != "":
            # create variable for concatination
            conditions.append(f"{column} {content}")

    if conditions:
        # Join conditions to concatinate SQL stment
        return base_query + " AND " + " AND ".join(conditions)
    else:
        return base_query

def pull_filtered_values(filter_params):
    con = sqlite3.connect(R"C:\Users\2920190K\Documents\Chem_database\Chem.db")
    cursor = con.cursor()

    query = build_query(filter_params)
    print("Executing SQL:", query)  # Debugging
    cursor.execute(query)
    
    filtered_results = cursor.fetchall()
    update_table(filtered_results)
    
    con.close()
    total_Rows_label.config(text=f"Total rows: {len(filtered_results)}")

#for filter button links to all other 
def create_filters():
    filter_params = {
            "Mol_Weight": max_mol_weight_input.get(),
            "LogP": LogP_input.get(),
            "LogD": LogD_input.get(),
            "H_bond_Acceptors": HBA_input.get(),
            "H_bond_doners": HBD_input.get(),
            "Rotatable_bonds": rotatablebonds_input.get(),
            "PSA": psa_input.get(),
            "ring_count":ring_count_input.get(),
            "fused_Aromatic_rings": fused_rings_input.get()}
    pull_filtered_values(filter_params)

export_button = tk.Button(root, text="filter", command= create_filters)
export_button.pack(side="bottom", pady=10, anchor="s")

current_Rows_label = tk.Label(root, text=f"current rows: {len(table.get_children())}")
current_Rows_label.place(x=10, y=10) 

total_Rows_label = tk.Label(root, text=f"total rows: {total_row_count}")
total_Rows_label.place(x=10, y=30) 


current_page=1

def next_page():
    global current_page
    current_page += 1
    rows = page_collect(current_page)  # Fetch the data for the next page
    update_table(rows)

def prev_page():
    global current_page
    if current_page > 1:
        current_page -= 1
        rows = page_collect(current_page)  # Fetch the data for the prev page
        update_table(rows)

  
nav_frame = tk.Frame(root)
nav_frame.pack()

prev_button = tk.Button(nav_frame, text="Previous", command=prev_page)
prev_button.grid(row=0, column=0, padx=10)

next_button = tk.Button(nav_frame, text="Next", command=next_page)
next_button.grid(row=0, column=1, padx=10)
'''''
'''''  
root.mainloop()
