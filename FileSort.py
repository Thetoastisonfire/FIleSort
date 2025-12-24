#-----------------------------------------------------------------------#
#                ----- File Sort Utility Tool -----                     #
#                                                                       #
#                      Made by Aidan Weigel                             #
#                      Created Dec 18th, 2025                           #
#                      Last Updated: Dec 18th, 2025                     #
#                                                                       #
#             To use this application, place this file                  #
#           in the folder you wish to sort. Then,                       #
#           configure desired settings and press 'Run'.                 #
#                                                                       #
#             To undo a sorted configuration, press                     #
#           'Restore Last Configuration'. This will                     #
#           revert all changes previously made, if                      #
#           its temporary storage file still exist.                     #
#                                                                       #
#-----------------------------------------------------------------------#


#-------- imports ----------
import os, shutil, time, datetime, sys, tempfile, json
# used to perform operating system operations
# used to move files
#used to track date and time
# used to perform operations that interact with the system?
# used to create temporary data files for storage
# also used for data file storage

    # used to import hash table functionality

from typing import Any
    # used to import type uncertainty safety checks

from typing import Dict, List
    # used to import Hash Table and List functionality 

from tkinter import Tk, TclError, Label, Button, Frame, BooleanVar, IntVar, Entry, Checkbutton
    # used to import the main GUI library used

from tkinter import messagebox, filedialog
    # used to pop up a message box when operations are performed
    # for UX/UI dialog box letting the user pick folders

# tkinter._test() # just tests if tkinter GUI library is installed
#--------------------------------


#-------- global variables ----------
folder_dir_path = "" # currently empty, needs to be chosen by user

#-------- CONSTANT global variables ----------
AGE_LIMIT_DAYS_DEFAULT = 3
NOW = time.time()

SCRIPT_PATH = os.path.abspath(sys.argv[0]) # gets path and name of this script, so it isn't affected by sorting
SCRIPT_NAME = os.path.basename(SCRIPT_PATH)

CATEGORIES: Dict[str, List[str]] = { # categories for file sorting
    
    # ===== Documents and Text =====
    "PDFs": [".pdf"],

    "Word": [".doc", ".docx", ".odt", ".rtf"],

    "Spreadsheets": [".xls", ".xlsx", ".csv", ".ods"],

    "Presentations": [ ".ppt", ".pptx", ".odp" ], 

    "Text": [ ".txt", ".md", ".log" ],

    # ===== Images =====
    "Images": [ ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".tif", ".webp", ".heic", ".heif", ".svg" ],

    "Photoshop": [".psd", ".psb"],

    "Illustrator": [".ai"],

    "InDesign": [".indd"],

    # ===== Audio and Video ====
    "Videos": [".mp4", ".mov", ".mkv"],

    "Audio": [".mp3", ".wav"],
    
    "Premiere Pro": [".prproj"],

    # ===== Installers (explicitly allowed) =====
    # no malware extensions included!!!
    "Installers": [".exe", ".msi", ".pkg", ".dmg", ".appimage"],
    
    # ===== Archives / Disk Images =====
    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz",
        ".bz2", ".xz", ".iso", ".bin"
    ],
    
    # ===== Code & Dev =====
    "Code": [
        # Programming languages
        ".py", ".js", ".ts", ".java", ".c", ".cpp", ".cs",
        ".go", ".rs", ".rb", ".php", ".swift", ".kt",

        # Web
        ".html", ".htm", ".css", ".scss",

        # Data / config
        ".json", ".xml", ".yaml", ".yml", ".toml", ".ini",

        # Scripts (safe to store, not auto-run)
        ".sh", ".bat", ".ps1",

        # Databases
        ".sql", ".db", ".sqlite"
    ],

    # ===== Data / Misc =====
    "Data": [".dat", ".tsv", ".parquet", ".feather"],

    # ===== Fonts =====
    "Fonts": [".ttf", ".otf", ".woff", ".woff2"],

    # ===== Ebooks =====
    "Ebooks": [".epub", ".mobi", ".azw", ".azw3", ".fb2"],

    # ===== 3D / CAD =====
    "3D": [".obj", ".fbx", ".stl", ".blend", ".dae", ".glb", ".gltf"],

    # ===== Other / suspicious
    "Other": [],
} # hash table!

RESTORE_FILE = os.path.join( # creates a restore_file path
        tempfile.gettempdir(), # gets tmp directory
        "folder_organizer_restore.json" # creates json storage folder in the tmp directory
    )
#------------------------------------------------------------------------------------------------
#------------------------------------------------------------------------------------------------
#------------------------------------------------------------------------------------------------

class Tkinter_GUI: # class for building user interface; uses python3's Tkinter

    # init variables, get reference to filesort (does NOT need storage class reference, this is frontend)
    def __init__(self):
        self.root: Tk = Tk() # create root; also explicit type creation
        self.fs = FileSort()
        self.dev_mode_ON = False # if True, this will enable all print() methods

        self.root.title("Folder Organizer")
        self.root.resizable(True, True)

        w = 420 # width for the Tk root
        h = 320 # height for the Tk root
        # calculate x and y coordinates for the Tk root window
        x = (self.root.winfo_screenwidth()/2) - (w/2) # width of screen/2 - window width
        y = (self.root.winfo_screenheight()/2) - (h/2) # height of screen/2 - window height
        # set the dimensions of the screen 
        # and where it is placed
        self.root.geometry('%dx%d+%d+%d' % (w, h, x, y))

        self.root.maxsize(1920, 1080)  # cap window at 1920x1080
        self.root.minsize(420, 320)    # optional: keep a minimum

        # ====== State variables ====== #
        self.organize_var = BooleanVar(value = True)


        self.affect_recent_files = BooleanVar(value = False)
        self.days_var = IntVar(value = AGE_LIMIT_DAYS_DEFAULT)
        self.days_var.trace_add("write", self.on_days_changed) 

        self.dry_run_var = BooleanVar(value = False) # changing this to True will default dry runs to 'ON,'
        self.show_advanced = BooleanVar(value = False)
        self.run_once = BooleanVar(value = False)

        # string of label for current folder path
        self.currFolderLabel = Label()

        self.build_ui() # call build_ui
    #endof init method

    #choose folder to change
    def choose_folder(self): # let the user choose which folder they want to organize
        folder = filedialog.askdirectory(
            title="Choose the folder you want to organize"
        )

        def lift_and_focus(): #inline method to lift and focus the window
    
            try:
                self.root.lift() # type: ignore # idk why it doesn't like this but its part of the lib sooo take that
                self.root.focus_force()
            except TclError:
                self.root.after(50, lift_and_focus)
        #window was closed, create a new one.

        self.root.after(50, lift_and_focus) # return focus to the application!

        global folder_dir_path # doing this lets you use the variable globally
        if not folder:
            folder_dir_path = "None" # set to null if not found
            self.currFolderLabel.config(text="No folder selected")
        else:
            folder_dir_path = folder # set to new folder path!
            self.fs.addNewFavoritePath()

            self.setTruncatedFolderPath(folder)


        self.update_run_button_state() # update run button

    def build_ui(self):
        
        title = Label(
            self.root,
            text="Folder Organizer Utility Tool",
            font=("Segoe UI", 14, "bold")
        )
        title.pack(pady=5) # create title label

        frame = Frame(self.root) # init the frame after the label
        frame.pack(fill="x", padx=12, pady=6) # add the padding; potentially add expand=True ?


        # equivalent of HStack 
        row = Frame(frame)
        row.pack(fill="x", padx=10, pady=10)
        
        chooseFile_btn = Button(
            row, # affects what container its in
            text="Choose which file to sort!",
            command=self.choose_folder
        )
        chooseFile_btn.pack(side="left")

        self.currFolderLabel = Label( # label for what folder is selected
            row,
            text="No folder selected",
            font=("Segoe UI", 10, "bold"),
            wraplength=400,
            justify="left"
        )
        self.currFolderLabel.pack( # this puts the label on the right for some reason?
            side="left",
            padx=10,
            fill="x",
            expand=True
        )
        
        global folder_dir_path # doing this lets you use the variable globally
        folder_dir_path = self.fs.getFavoritePath() # get json stored favorite path, if any
        if folder_dir_path != "":
            self.setTruncatedFolderPath(folder_dir_path)

        #include recent files
        Checkbutton(
            frame,
            text="Affect recent files",
            variable=self.affect_recent_files,
            command=self.toggle_days_entry #if include recent files, render age var invisible
        ).pack(anchor="w", pady=(8, 0)) # include recent files = allow the file organizer to touch files previously stopped by age_limit_days

        # age var that toggles frame including age_limit_days
        self.days_frame = Frame(frame)
        self.days_frame.pack(anchor="w", padx=24, pady=(2, 6)) 

        Label(self.days_frame, text="Only affect files older than").pack(side="left") #clarifies what its doin
        self.days_entry = Entry(
            self.days_frame,
            width=4,
            textvariable=self.days_var,
        )
        self.days_entry.pack(side="left", padx=4)
        Label(self.days_frame, text="days").pack(side="left") #full text reads "Only affect files older than X days"

        self.toggle_days_entry() # actually toggle the thingie


        button_frames = Frame(frame)
        button_frames.pack(anchor="w", padx=24, pady=(14, 8)) 

        # Restore button = restore last organization configuration
        self.restore_btn = Button(
            button_frames,
            text="Restore last folder configuration",
            command=self.restore_action
        )
        self.restore_btn.pack(side="left", padx=(0, 8))
        self.update_restore_button_state() # check whether there's previous config info; if not, greys out the button
        
        # Run button
        self.run_btn = Button(
            button_frames,
            text="Run",
            command=self.run_action # will only run if a valid folder is selected
        )
        self.run_btn.pack(side="left")
        self.update_run_button_state()

        # Advanced toggle
        adv_button = Button(
            frame,
            text="Advanced ▸",
            command=self.toggle_advanced
        )
        adv_button.pack(anchor="w", pady=(60, 4))

        # Advanced frame
        self.advanced_frame = Frame(frame)

        #just printing the actions, don't actually run the code
        Checkbutton(
            self.advanced_frame,
            text="Dry run (runs without affecting files)",
            variable=self.dry_run_var,
            command=self.update_restore_button_state # update the restore button when toggling dry run
        ).pack(anchor="w", padx=12)

    #endof buildUI method

    # return truncated version of folder
    def setTruncatedFolderPath(self, fullFolderPath: str):
        # split so only the last two directory components are shown; doesn't trigger if less than 2 components
        parts = fullFolderPath.split(os.sep) # split to
        if len(parts) > 2: # if more than two, only shows the last ones
            last_two = os.path.join(*parts[-2:])
            self.currFolderLabel.config(text=last_two) # updates label
        else:
            self.currFolderLabel.config(text=fullFolderPath) #otherwise just uses the whole thing

    # updates when the days variable window is changed by the user
    def on_days_changed(self, *args: Any) -> None:
        value = -1

        try: # skip if not a number
           value = int(self.days_var.get()) #get IntVar variable
        except (TclError, ValueError):
            self.days_var.set(3)
            return  
        
        age = max(1, min(value, 1000)) # clamp; 1 <= days_var <= 1000
        self.days_var.set(age)
        
        if self.dev_mode_ON: print("Days changed to:", age)

    # toggles whether the 'days' variable can be changed; 
    # if the user does NOT want to skip recent files, then the variable can be changed
    def toggle_days_entry(self):
        if self.affect_recent_files.get(): # if YES, skip recent files
            self.days_entry.configure(state='disabled')
            self.days_var.set(0) # set to zero to like, show that its zeroed out

        else:
            self.days_entry.configure(state='normal')
            self.days_var.set(AGE_LIMIT_DAYS_DEFAULT) # set to the current file age limit

    # toggles advanced options dropdown
    def toggle_advanced(self):
        if self.show_advanced.get():
            self.advanced_frame.pack_forget()
            self.show_advanced.set(False)
        else:
            self.advanced_frame.pack(anchor="w")
            self.show_advanced.set(True)

    def restore_action(self): # restores previous file configuration; only stores the last file configuration
        if os.path.exists(RESTORE_FILE):
            if self.dev_mode_ON: print("Dry run var is currently:",self.dry_run_var.get())

            messagebox.showinfo("Restored Previous File Locations", (f"Restored Previous File Locations!") ) # quick message to give feedback to user
            self.fs.unsort_files(self.dry_run_var.get())

            self.update_restore_button_state()
        else:
            if self.dev_mode_ON: print("no json storage file found at", RESTORE_FILE,"...")
        # add restoration action

    def update_restore_button_state(self): # check whether there's previous config info; if not, greys out the button
        if self.dry_run_var.get(): # only affect the restore button if its a dry run
            self.restore_btn.config(state="normal") # if dry run, keep it on
            self.dev_mode_ON = True # turn dev printing on if dry running
            return

        self.dev_mode_ON = False  # turn dev printing OFF if NOT dry running

        if self.fs.hasRestoreData(): #if nothing to restore from, disable the button
            self.restore_btn.config(state="normal")
        else:
            self.restore_btn.config(state="disabled")
    
    def update_run_button_state(self): # check whether there's previous config info; if not, greys out the button
        #not going to interact with dev mode or dry run
        if folder_dir_path != "": #if nothing to restore from, disable the button
            self.run_btn.config(state="normal")
        else:
            self.run_btn.config(state="disabled")
    
    # run action; will show a message and store files
    def run_action(self): 
        if folder_dir_path == "": # in case folder path is still null
            return
        
        # if the user toggles "affect recent files"; either gives user-selected day age limit, or sets a 0 day limit
        tmp_daysChecker = 0 if self.affect_recent_files.get() else self.days_var.get()

        config: Dict[str, Any] = {
            "folder_dir_path": folder_dir_path,
            "include_recent": self.affect_recent_files.get(),
            "days_old": self.days_var.get(),
            "dry_run": self.dry_run_var.get(),
        }

        if (tmp_daysChecker > 0): # if including files that are X days old
            summary = (
                f"Organized files at\n"
                f"Folder: {config['folder_dir_path']}\n"
                f"Included recent files: {config['include_recent']}\n"
                f"File Age threshold (Days): {config['days_old']}\n"
                f"Dry run: {config['dry_run']}"
            )
        else:
            summary = (
                f"Organized files at\n"
                f"Folder: {config['folder_dir_path']}\n"
                f"Included recent files (Less than One Day Old)\n"
                f"Dry run: {config['dry_run']}"
            )
            
        # user-facing summary
        if os.path.exists(os.path.join(folder_dir_path, "Other")): 
            summary += (
                "\n\n⚠ WARNING:\n"
                "Some files could not be categorized and were placed in the 'Other' folder.\n"
                "Please review them manually."
            ) # output warning if there were other files, cause they might be suspicious...

        messagebox.showinfo("Organized Files!", summary)# user-facing summary, potentially includes warning


        self.fs.sort_files(self.dry_run_var.get(), self.days_var.get()) #sort files
        self.update_restore_button_state()
        
        if not (self.run_once.get()): #if the program was not already run, it now shows it has run at least once
            self.run_once.set(True)

        # self.root.destroy() #this closes the application, but I don't need it I think

    def runMainLoop(self):
        
        self.root.mainloop()

class FileSort:
    def __init__(self):

        #Hash table to store affected files for backup
        self.affectedFilesTable: Dict[str, str] = {}  # key: original path, value: destination path

        self.storage = PrevConfigStorage(self.affectedFilesTable)
        

    def old_enough(self, path: str, ageLimit: int) -> bool: #checks if the file is a day old
    
        return (NOW - os.path.getmtime(path)) > ageLimit * 86400


    #------------------------- MAIN FILE SORTING METHOD ------------------------------
    def sort_files(self, is_dry_run: bool, ageLimit: int): # takes dry run capability bool and day age limit

        for file in os.listdir(folder_dir_path): # for each file in the directory
            if file == SCRIPT_NAME: # skip the script, or it'll get moved too!
                continue
             
            src = os.path.join(folder_dir_path, file) # get source of the file


            if not os.path.isfile(src):
                if is_dry_run: print("file at path", src, "not found!")
                continue
            if not self.old_enough(src, ageLimit): # skip if not allowed to affect recent files AND file is NOT old enough 
                    if is_dry_run: print("file at path", src, "is not old enough!") # also not A and not B = not (A OR B)
                    continue

            ext = os.path.splitext(file)[1].lower() # get the extenstion of the file type

            for folder, exts in CATEGORIES.items():
                if ext in exts:     
                    dest_dir = os.path.join(folder_dir_path, folder) #directory of folder
                    dest_path = os.path.join(dest_dir, file) #path of file

                    if is_dry_run:
                        print("Dry run: created directory as outlined in the Categories table: folder name is ", dest_dir)
                        print("Dry run: moved file", file,"into folder:", dest_dir)
                    else:
                        os.makedirs(dest_dir, exist_ok=True) #mkdir
                        shutil.move(src, dest_path) #mv file to new dir


                    self.affectedFilesTable[src] = (dest_path) #save new file path as backup; source path is key, destination path is value
                    break
            
            # update the json storages' current hash table, then save it
            self.storage.updateTable(self.affectedFilesTable)
            self.storage.save_restore_table(is_dry_run)
                    
            #don't need to delete unused folders that were created, because it only generates folders for files that exist
    #------------------------- ENDOF MAIN FILE SORTING METHOD ------------------------------

    def unsort_files(self, is_dry_run: bool) -> bool: #returns flag that says whether files were successfully unsorted or not
        """
        Restore files moved by sort_files using  affectedFilesTable
        and remove empty folders created in CATEGORIES.
        
        affected_files: dict {original_path: destination_path}
        """
        if is_dry_run: print("Attempting to unsort files...")

        unsort_success_flag = False #flag to keep track of whether it was able to unsort files

        self.affectedFilesTable = self.storage.load_restore_table(is_dry_run) # load table, if it exists

        if len(self.affectedFilesTable) == 0: # if table was empty
            if is_dry_run: print("Could not find / retrieve json data...")
        else: # successfully moved stored values to this class' hash table instance
            if is_dry_run: print("Successfully retrieved json data.")

        # first, searches through hash table to 
        for sourcePath, destPath in self.affectedFilesTable.items(): # returns the key and value as i and v, enumerating through the table
            if os.path.exists(destPath):
                try:

                    if not is_dry_run: shutil.move(destPath, sourcePath) 

                    if is_dry_run: print(f"Moved file at '{destPath}' back to '{sourcePath}'")
                    if not unsort_success_flag: unsort_success_flag = True
                except Exception as e:
                    if is_dry_run: print(f"Failed to move file at '{destPath}' back: {e}")
            else:
                if is_dry_run: print(f"File at '{destPath}' not found, skipping...")
        
        # next, delete empty folders created in CATEGORIES
        for folder in CATEGORIES.keys():
            restoreFolder_Path = self.storage.getPrevFolder()
            if restoreFolder_Path == "":
                continue
            folder_path = os.path.join(restoreFolder_Path, folder)
            if os.path.exists(folder_path): # if folder exists
                try:
                    # try to remove it IF there's no files inside
                    if not os.listdir(folder_path):
                        if not is_dry_run: 
                            os.rmdir(folder_path) # removes folders; respects dry run
                        else:
                            print(f"Removed empty folder '{folder_path}'")
                        if not unsort_success_flag: unsort_success_flag = True
                except Exception as e:
                    if is_dry_run: print(f"Failed to remove folder '{folder_path}': {e}")

        if unsort_success_flag and not is_dry_run:
            self.affectedFilesTable.clear() # don't clear the hash table unless it was used successfully, just in case
            self.storage.cleanup_restore_file((is_dry_run)) # delete json tmp file
            return True
        
        return False # default returns that it was unsuccessful
    #endof unsort method


    def addNewFavoritePath(self):
        self.storage.updateStoredPath()

    def getFavoritePath(self) -> str:
        return self.storage.getStoredPath()

    def hasRestoreData(self) -> bool:
        return self.storage.hasFilesData()

class PrevConfigStorage: # stores the previous file configuration so it may be accessed and undone later

    # init restore file, import hash table
    def __init__(self, dataToSave: Dict[str, str]):
        # self.RESTORE_FILE = RESTORE_FILE # I don't think this instance is needed but keeping just in case
        self.affectedFilesTable = dataToSave # create instance of the given hash table of directory paths

    def updateTable(self, dataToSave: Dict[str, str]): # just to manually update the table
        self.affectedFilesTable = dataToSave
        
    def updatePayload(self):
        self.payload : Dict[str, Any] = {}
        if os.path.exists(RESTORE_FILE): # its called restore file but it also saves the favorite folder path
            with open(RESTORE_FILE, "r", encoding="utf-8") as f:
                try:
                    self.payload = json.load(f)
                except Exception: # json.JSONDecodeError
                    #print(f"Failed to move file at '{destPath}' back: {e}")
                    self.payload = {} # giving blank template
        
        self.payload.setdefault("_meta", {}) # set meta stuff
        self.payload["_meta"]["favorite_folder"] = folder_dir_path # set favorite folder
        self.payload.setdefault("files", {}) # set file stuff

        # ensure _meta exists
        #self.payload.setdefault("_meta", {}) # maybe add setdefault for files?
        #self.payload.setdefault("files", {}) 
       

    # update the user preference folder in meta data
    def updateStoredPath(self):
        self.updatePayload() #update payload with loaded data

        self.payload["_meta"]["favorite_folder"] = folder_dir_path

        # write back safely
        with open(RESTORE_FILE, "w", encoding="utf-8") as f: # w means 'write' btw
            json.dump(self.payload, f, indent=2)
        #endof updateStoredPath method

    # get the user preference folder path (without changing anything)
    def getStoredPath(self) -> str:
        if not os.path.exists(RESTORE_FILE): # if json file doesn't exists, return null
            #print("couldn't get json path, file not found...")
            return folder_dir_path
        
        with open(RESTORE_FILE, "r", encoding="utf-8") as f:
            try:
                payload = json.load(f)

            except json.JSONDecodeError:
                #print("couldn't get json path, json decoding error...")
                return folder_dir_path

        #print("found favorite folder path!")
        return payload.get("_meta", {}).get("favorite_folder")

    def getPrevFolder(self) -> str:
        if not os.path.exists(RESTORE_FILE): # if json file doesn't exists, return null
            #print("couldn't get json path, file not found...")
            return ""
        
        with open(RESTORE_FILE, "r", encoding="utf-8") as f:
            try:
                payload = json.load(f)

            except json.JSONDecodeError:
                #print("couldn't get json path, json decoding error...")
                return ""

        #print("found favorite folder path!")
        return payload.get("_meta", {}).get("folder")

    # checks if theres any files data to be used
    def hasFilesData(self) -> bool:
        self.updatePayload()
        filesTable = self.payload.get("files")
        return bool(filesTable) # returns true if it exists, false if its null

    # create tmp file; respects dry_run config
    def save_restore_table(self, dry_run: bool):
        favFolder_Path = self.getStoredPath() #copy stored path in case it gets overwritten
        
        if not self.affectedFilesTable: # if null or not accessible, return
            if dry_run: print("File table not found, unable to restore...")
            return
        
        restore_payload: Dict[str, Any] = { # create payload with metadata 
            "_meta": {
                "created": datetime.datetime.today().isoformat(),
                "folder": folder_dir_path,
                "favorite_folder": favFolder_Path
            },
            "files": self.affectedFilesTable
        }

        with open(RESTORE_FILE, "w", encoding="utf-8") as f: # finds the file
            if dry_run:
                print("saved restore data:", restore_payload) 
            else:
                json.dump(restore_payload, f, indent=2) #creates json storage file, encodes with utf-8

        #if dry run, print to terminal
        if dry_run: print("Restore data saved to", RESTORE_FILE)

    # load tmp file if it exists
    def load_restore_table(self, dry_run: bool) -> Dict[str, str]: 
        # translates json storage file to usuable hash table; returns table if it worked, None if not
        
        if not os.path.exists(RESTORE_FILE):
            if dry_run: print("No restore data found. ") # this method wouldn't work on dry runs so it'll just return this
            return {}
        
        try:
            with open(RESTORE_FILE, "r", encoding="utf-8") as f: # open folder path, load file
                fileData = json.load(f) # load file data
                meta = fileData.get("_meta", {}) # currently not accessing meta data, but its there just in case
                if dry_run: print("Loaded Restore Data:", meta["created"])

                self.affectedFilesTable = fileData.get("files") # get actual hash table

                return self.affectedFilesTable
        except Exception:
            if dry_run: print("restore file appears to be corrupted, cannot open")
            return {}

        return {} #default to false if something went wrong

    # remove tmp file
    def cleanup_restore_file(self, dry_run: bool):
        if os.path.exists(RESTORE_FILE):
            if not dry_run: 
                # os.remove(RESTORE_FILE) # only removes if its a dry run, but still checks
                self.deletePrevHashTable()
                self.affectedFilesTable.clear() # also clear the code instance hash table
            if dry_run: print("Restore data cleaned up.")

    # deletes stored hash table data in the json
    def deletePrevHashTable(self):
        self.updatePayload()

        # delete any information in files
        self.payload["files"] = {}

        # write back safely
        with open(RESTORE_FILE, "w", encoding="utf-8") as f: # w means 'write' btw
            json.dump(self.payload, f, indent=2)
        #endof deletePrevHashTable method

def main():
    tGUI = Tkinter_GUI()

    tGUI.runMainLoop() # run GUI loop!


if __name__ == "__main__":
    main()