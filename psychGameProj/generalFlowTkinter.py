### File for various windows in the experiment for use in the general script
import tkinter as tk
import pandas as pd

from tkinter import ttk,messagebox,scrolledtext

### Primary Experiment Script Object
class Experiment(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Experiment")
        self.geometry("750x750")

        ### Store stored information in the primary experiment
        self.demographicsDate=None
        self.demographicsDF=None #dataframe-specific

        self.currentFrame=None
        self.showIntroWindow()

    def switchFrame(self,frameClass):
        if self.currentFrame is not None:
            self.currentFrame.destroy()

        self.currentFrame=frameClass(self)
        self.currentFrame.pack(fill="both",expand=True)

    ### Create function to switch the frame to the intro window
    def showIntroWindow(self):
        self.switchFrame(introductionWindow)

    ### Create function to switch to the demographics collection window + demographics save
    def showDemosWindow(self):
        self.switchFrame(demographicsWindow)

    def saveDemographics(self,dataDict):
        self.demographicsData = dataDict
        self.demographicsDF=pd.DataFrame([dataDict])

        print("Saved Demographics Information")
        ### Calls the consent window
        self.showConsentWindow()
        
        
    ### Function for next consent portion (tkinter window with consent form information)
    def showConsentWindow(self):
        self.switchFrame(consentWindow)

    ### Function for introducing nonrecorded practice rounds of the simple one.  (tkinter window)
    def showPracticeIntro(self):
        self.switchFrame(practiceWindow)
        
    ### Practice Rounds of the simple active no barrier (2x single shot) (2x but with the shot at the end)

    ### Function for introducing the active no barrier single shot

    ### Function for active no barrier non single shot

    ### Introduce Barriers portion (tkinter window)

    ### Function for active barriers single shot

    ### Function for active barriers nonsingle shot

    ### Introduce inactive (tkinter window)

    ### Function for inactive nonbarriated single shot

    ### Function for inactive barriated single shot

    ### Function for inactive nonbarriated multishot

    ### Function for inactive barriated multishot

    ### Finishing page, with a thank you.  Include further instructions on the next one, which are also present in the README portion.  This will also be a tkinter window
            
### Object class for introduction window; inherits from initial window and allows for a general frame of modularity.  
class introductionWindow(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction Window")

        ### Heading/Title
        title = tk.Label(
            self, 
            text = "TITLE",
            font = ("Arial",24,"bold"),
            wraplength=710,
            justify="center",
            height=4)
        title.pack()

        ### Introductory Paragraph
        intro = tk.Label(
            self, 
            text = "You will be asked to answer a few questions about your demographics, and will be asked to complete a few simple tasks.",
            font = ("Arial", 12),
            wraplength=720,
            justify="center")
        intro.pack(padx=20,pady=10,anchor="w")

        ### Continue Button
        self.continueButton=tk.Button(self,text="Continue",width=12,command=master.showDemosWindow)
        self.continueButton.pack()

### Object class for the demographics window; will have various text/selection boxes.  
class demographicsWindow(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Demographics Information Collection Window")

        title = tk.Label(
            self,
            text = "You will be asked a few questions regarding your demographics; please type your answers into the boxes below.",
            font = ("Arial",12),
            wraplength=710,
            justify="center")
        title.pack(pady=10)

        ###Add a new portion which specifically outlines textbox filling (2 columns/ 1 row down the middle)

        ### Participant Age
        ageLabel=tk.Label(self, text="Age:",justify="left")
        ageLabel.pack(pady=(15,5))
        
        self.dataEntry1=tk.Entry(self,width=30,font=("Arial",10))
        self.dataEntry1.pack(pady=5)
        
        ### Participant Gender
        genderLabel= tk.Label(self,text="Gender:")
        genderLabel.pack(pady=(15,5))
        
        genderOptions=["Male","Female","Prefer Not to Say","Prefer to Self-Describe"]
        self.genderDropdown=ttk.Combobox(self,values=genderOptions,state="readonly")
        self.genderDropdown.set("Select Gender")
        self.genderDropdown.pack(pady=5)

        self.genderDropdown.bind("<<ComboboxSelected>>",self.toggleSelfDescribe)
        
        self.selfDesc=tk.Entry(self,width=30,font=("Arial",10))

        ### Submit button/data confirmation
        self.confirmButton=tk.Button(self, text="Continue",width=12,command=self.submitDemosData)
        self.confirmButton.pack(pady=25)

    ### Function to toggle the self-description event to allow custom data entry
    def toggleSelfDescribe(self,event=None):
        if self.genderDropdown.get()=="Prefer to Self-Describe":
            self.selfDesc.pack(pady=5,after=self.genderDropdown)
            self.selfDesc.focus()
        else:
            self.selfDesc.pack_forget()
            self.selfDesc.delete(0,tk.END)

    ### Function for grabbing/compiling the demographics information
    def getDemographicsInfo(self):
        gender=self.genderDropdown.get()

        if gender=="Prefer to Self-Describe":
            endGender=self.selfDesc.get().strip()
        else:
            endGender=gender

        return {"Age":self.dataEntry1.get().strip(),
                "Gender": endGender}
        
    ###Confirm that all necessary boxes have been filled in
    def submitDemosData(self):
        data=self.getDemographicsInfo()

        if not data["Age"].isdigit():
            messagebox.showwarning("Missing Information","Please enter a valid age.")
            return
        if data["Gender"] in ("Select Gender",""):
            messagebox.showwarning("Missing Information","Please select or enter a gender.")
            return

        self.master.saveDemographics(data)

### Consent Window class
class consentWindow(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Volunteer Consent Collection Window")
        
        ### Heading/Title
        title = tk.Label(
            self, 
            text = "INFORMED CONSENT",
            font = ("Arial",24,"bold"),
            wraplength=710,
            justify="center",
            height=4)
        title.pack()

        ### Add a section regarding the details of the form + a scroll bar if necessary
        consentFormArea=scrolledtext.ScrolledText(self,wrap=tk.WORD,font=("Arial",12),padx=10,pady=10)
        consentFormArea.pack(fill=tk.BOTH,expand=True)

        ### INSERT CONSENT FORM TEXT BETWEEN THE QUOTATION MARKS BELOW
        actualConsentFormText= "Long paragraph goes here...\n\n"*30 #the 30 just generates the dummy text.  Delete when actually using.

        ### Just inserts the end after dynamically reading the length. 
        consentFormArea.insert(tk.END,actualConsentFormText)
        consentFormArea.config(state=tk.DISABLED) ### Read-Only

        agreeButton=tk.Button(self,text="Agree and Continue",font=("Arial",12),width=15,command=master.showPracticeIntro)
        agreeButton.pack(pady=(0,20))

### Practice Window Class; this will actually have a short explanation of the task and then will take the volunteer to a test round using the game code.  
class practiceWindow(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Tutorial/Practice Runs")

        pass

def main():
    flow=Experiment()
    flow.mainloop()

main()
