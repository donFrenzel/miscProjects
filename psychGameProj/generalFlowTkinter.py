### File for various windows in the experiment for use in the general script
import tkinter as tk
import pandas as pd

from tkinter import ttk,messagebox,scrolledtext

from mainGameFile import game1
from soundEstimatorTkinter import volumeSelectorWindow

### Primary Experiment Script Object
class Experiment(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Experiment")
        self.geometry("750x750")

        ### Store stored information in the primary experiment
        self.demographicsData=None
        self.demographicsDF=None #dataframe-specific

        self.resultsData=None
        self.resultsDF=None

        self.currentFrame=None
        self.showIntroWindow()

        self.tutorialFinished=False

    def switchFrame(self,frameClass):
        if self.currentFrame is not None:
            self.currentFrame.destroy()

        self.currentFrame=frameClass(self)
        self.currentFrame.pack(fill="both",expand=True)


    ### create function for calling the window frame one; dataDict will be input from the gamemode.  
    def selectVolume(self,mode,singleShot,audioFileName,soundVol,dataDF,tutorial=0):
        self.withdraw() ###closes other windows

        volumeSelector=volumeSelectorWindow(self, audioFileName)
        estimatedVol=volumeSelector.run()/100
        soundDiff=estimatedVol-soundVol

        self.deiconify() ### closes itself
        
        ### If tutorial mode is 1, then do nothing
        if tutorial==0:
            if dataDF.empty: ### Check if the dataframe is empty, else you
                generalDF=pd.DataFrame([{'mode':mode,'single shot':singleShot,'passive':1,'Est. Sound Vol':estimatedVol,'Estimated Sound Difference':soundDiff}])
            else:
                generalDF=(dataDF.copy()) #avoids pandas errors

                generalDF['Est. Sound Vol']=estimatedVol
                generalDF['Estimated Sound Difference']=soundDiff

            ### Automatically concatenates new results onto currently-collected data, and organizes it into those categories.
            self.resultsDF=pd.concat([self.resultsDF,generalDF],ignore_index=True)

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
    def runPracticeVersion(self):
        ### DO NOT CHANGE; these help the general flow to be better. 
        self.withdraw()
        self.update()

        ### Define initial practice variables
        gamemodes=[0,1,0,1] ### Gamemode inputs for the game
        isSingleShot=[0,0,1,1] ### Whether or not it gets one after every single test or not.
        numTrials=[1,1,2,2] ### Total num trials per gamemode.  
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        for i in range(len(gamemodes)):
            g=game1()
            generalResults=g.gameLoop(gamemodes[i],numTrials[i],audioFileName,soundVol,0)
            self.selectVolume(gamemodes[i],1,audioFileName,soundVol,generalResults,1)                

            if generalResults is False:
               break
            
        self.deiconify()
        ### Used for tracking
        self.tutorialFinished=True
        self.switchFrame(practiceWindow)

    ### Function to introduce active no barrier single shot
    def showActNobarSSIntro(self):
        self.switchFrame(actNobarSSIntro)
            
    ### Function for active no barrier single shot (Act,Nobar,SS)
    def runActNobarSS(self):
        self.withdraw()
        self.update()

        gamemode=0 #no barrier
        isSingleShot=1 #Single Shot
        isPassive=0 #is passive
        recordMoves=1 #records moves for later use
        numTrials=5 #def number of trials
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        ### Will loop per trial.  m 
        for i in range(numTrials):
            g=game1()
            generalResults=g.gameLoop(gamemode,1,audioFileName,soundVol,isSingleShot,isPassive,recordMoves)
            self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

            if generalResults is False:
                break
        self.deiconify()
        ### Go to next frame; intro is part of this; copypaste it all.  
        self.switchFrame(actBarSSIntro)
        
    ### Function for active barriers single shot
    def runActBarSS(self):
        self.withdraw()
        self.update()

        gamemode=1
        isSingleShot=1
        recordMoves=1
        isPassive=0
        numTrials=5
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        for i in range(numTrials):
            g=game1()
            generalResults=g.gameLoop(gamemode,1,audioFileName,soundVol,isSingleShot,isPassive,recordMoves)
            self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

            if generalResults is False:
                break
        self.deiconify()
        ### Go to next frame; intro is part of this; copypaste it all.  
        self.switchFrame(actNobarMSIntro)

    ### Function for active nonbarrier multishot
    def runActNobarMS(self):
        self.withdraw()
        self.update()

        gamemode=0
        isSingleShot=0
        isPassive=0
        recordMoves=1
        numTrials=5
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        g=game1()
        generalResults=g.gameLoop(gamemode,numTrials,audioFileName,soundVol,isSingleShot,isPassive,recordMoves)
        self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

        self.deiconify()
        self.switchFrame(actBarMSIntro)

    ### Function for active barriers multishot
    def runActBarMS(self):
        self.withdraw()
        self.update()

        gamemode=1
        isSingleShot=0
        isPassive=0
        recordMoves=1
        numTrials=5
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        g=game1()
        generalResults=g.gameLoop(gamemode,numTrials,audioFileName,soundVol,isSingleShot,isPassive,recordMoves)
        self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

        self.deiconify()
        self.switchFrame(passiveIntro)

    ### UP TO HERE WORKS FULLY

    ### Inactive Barrier nonBarriated Single Shot Introduction
    def showPassNobarSSIntro(self):
        self.switchFrame(passNobarSSIntro)

    ### Function for inactive nonbarriated single shot
    def runPassNobarSS(self):
        self.withdraw()
        self.update()

        gamemode=0
        isSingleShot=1
        isPassive=1
        recordMoves=0
        ###This will be a simple list array in which each indice contains the file name relevant so that it might be ran through.          
        recordedFiles=['active_nobarrier_singleshot_recording1.json',
                       'active_nobarrier_singleshot_recording2.json',
                       'active_nobarrier_singleshot_recording3.json',
                       'active_nobarrier_singleshot_recording4.json',
                       'active_nobarrier_singleshot_recording5.json']
        numTrials=5
        
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        for i in range(numTrials):
            g=game1()
            generalResults=g.gameLoop(gamemode,1,audioFileName,soundVol,isSingleShot,isPassive,recordMoves,recordedFiles[i])
            self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

        self.deiconify()
        self.switchFrame(passBarSSIntro)

    ### Function for inactive barriated single shot
    def runPassBarSS(self):
        self.withdraw()
        self.update()

        gamemode=1
        isSingleShot=1
        isPassive=1
        recordMoves=0
        ###This will be a simple list array in which each indice contains the file name relevant so that it might be ran through.          
        recordedFiles=['active_barrier_singleshot_recording1.json',
                       'active_barrier_singleshot_recording2.json',
                       'active_barrier_singleshot_recording3.json',
                       'active_barrier_singleshot_recording4.json',
                       'active_barrier_singleshot_recording5.json']
        numTrials=5
        
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        for i in range(numTrials):
            g=game1()
            generalResults=g.gameLoop(gamemode,1,audioFileName,soundVol,isSingleShot,isPassive,recordMoves,recordedFiles[i])
            self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

        self.deiconify()
        self.switchFrame(passNobarMSIntro)

    ### Function for inactive nonbarriated multishot; these will have just one full
    def runPassNobarMS(self):
        self.withdraw()
        self.update()

        gamemode=0
        isSingleShot=0
        isPassive=1
        recordMoves=0
        recordedFile='active_nobarrier_multishot_recording1.json'
        numTrials=5
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        g=game1()
        generalResults=g.gameLoop(gamemode,numTrials,audioFileName,soundVol,isSingleShot,isPassive,recordMoves,recordedFile)
        self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

        self.deiconify()
        self.switchFrame(passBarMSIntro)

    ### Function for inactive barriated multishot
    def runPassBarMS(self):
        self.withdraw()
        self.update()

        gamemode=1
        isSingleShot=0
        isPassive=1
        recordMoves=0
        recordedFile='active_barrier_multishot_recording1.json'
        numTrials=5
        audioFileName='mixkit-censorship-beep-1082.wav'
        soundVol=0.70

        g=game1()
        generalResults=g.gameLoop(gamemode,numTrials,audioFileName,soundVol,isSingleShot,isPassive,recordMoves,recordedFile)
        self.selectVolume(gamemode,isSingleShot,audioFileName,soundVol,generalResults)

        self.deiconify()
        self.switchFrame(thankyouWindow)

    ### Finishing page, with a thank you.  Include further instructions on the next one, which are also present in the README portion.  This will also be a tkinter window.  Hitting a specialized
    ### save button allows for the data to be made into a specialized spreadsheet which is then to be emailed to somebody.  

    ### Create a function in the game fule that actively saves all of the data from game inputs (toggle setting with specific filename, then a mode which requires a file input,
    ### and after having the file input will function.  
        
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

        title = tk.Label(
            self,
            text='TUTORIAL',
            font=('Arial',24,'bold'),
            wraplength=710,
            justify='center',
            height=2)
        title.pack()

        bodyText=tk.Label(
            self,
            text = ("Your objective is to move the red square from the right side of the screen to the finish line on the left, upon contact a sound will play and you will be asked to measure it."
            "You will complete that task three times: For the first, you will be asked right away to estimate the sound's loudness; for the second and third, you will be asked to measure the sound"
            " only after the third trial has been completed.  Next, you will complete the same task, but with a barrier.  It will have the same pattern."),
            font = ("Arial", 12),
            wraplength=720,
            justify="center")
        bodyText.pack()

        ###button to activate master.command for running the first version of the game.
        if self.master.tutorialFinished==False:
            continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runPracticeVersion)
            continueButton.pack(pady=(0,20))
        else:
            nextButton=tk.Button(self,text="Next",font=("Arial",12),width=15,command=master.showActNobarSSIntro)
            nextButton.pack(pady=(0,20))

### Active, No Barrier, Single Shot Intro Window
class actNobarSSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Active, No Barrier, Single Shot")

        text=tk.Label(self,
                       text=("Your objective is to move the red square to the finish line on the other side.  Please do this as quick as possible.  After each run you will be asked "
                             "to estimate the volume of the sound you heard.  There will be X total trials"),
                       font=("Arial",12),
                       wraplength=720,
                       justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runActNobarSS)
        continueButton.pack(pady=(0,20))

### Active, Barrier, Single Shot Intro Window
class actBarSSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Active, Barrier, Single Shot")

        text=tk.Label(self,
                      text=("Your objective is the same as before, except there is now a barrier which you cannot touch without being sent back.  Please reach the finish line as soon as possible"),
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runActBarSS)
        continueButton.pack(pady=(0,20))
        

### Active, No Barrier, Multi Shot Intro Window
class actNobarMSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Active, No Barrier, Multi-shot")

        text=tk.Label(self,
                      text=("Your objective remains the same.  This has no barrier, however you will only be asked to estimate the sound you heard after completing 5 trials."),
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runActNobarMS)
        continueButton.pack(pady=(0,20))
        

### Active, Barrier, Multi Shot Intro Window
class actBarMSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Active, Barrier, Multi-shot")

        text=tk.Label(self,
                      text=("Your objective remains the same.  This has a barrier.  As previously, you will only be asked to estimate the sound you heard after completing 5 trials."),
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runActBarMS)
        continueButton.pack(pady=(0,20))

### Introduce Passive Modes
class passiveIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Passive Challenges")

        text=tk.Label(self,
                      text=("You will now be given a different objective: An AI is now in control of the red square, you will be asked to watch, and then, when it completes the challenge"
                            ", estimate the volume of the sound it made."),
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.showPassNobarSSIntro)
        continueButton.pack(pady=(0,20))

### Passive, No Barrier, Single Shot Intro Window
class passNobarSSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Passive, No Barrier, Single Shot")

        text=tk.Label(self,
                      text="You will watch the AI solve the puzzle without a barrier, and, following each solution, you will be asked to estimate the volume of the sound.",
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runPassNobarSS)
        continueButton.pack(pady=(0,20))

        
### Passive, Barrier, Single Shot Intro Window
class passBarSSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Passive, Barrier, Single Shot")

        text=tk.Label(self,
                      text="You will watch the AI solve the puzzle with a barrier, and, following each solution, you will be asked to estimate the volume of the sound.",
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runPassBarSS)
        continueButton.pack(pady=(0,20))

### Passive, No Barrier, Multi Shot Intro Window
class passNobarMSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Passive, No Barrier, Multi Shot")

        text=tk.Label(self,
                      text="You will watch the AI solve the puzzle without a barrier, and, following the round of solutions, you will be asked to estimate the volume of the sound.",
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runPassNobarMS)
        continueButton.pack(pady=(0,20))
        

### Passive, Barrier, Multi Shot Intro Window 
class passBarMSIntro(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Introduction to Passive, Barrier, Multi Shot")

        text=tk.Label(self,
                      text="You will watch the AI solve the puzzle with a barrier, and, following the round of solutions, you will be asked to estimate the volume of the sound.",
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        continueButton=tk.Button(self,text="Continue",font=("Arial",12),width=15,command=master.runPassBarMS)
        continueButton.pack(pady=(0,20))

class thankyouWindow(tk.Frame):
    def __init__(self,master):
        super().__init__(master)
        master.title("Thank you for participating!")

        text=tk.Label(self,
                      text=("Thank you for participating in this experiment!  Thank you for your time and data!  Please navigate to the download folder; there will be "
                            "two files: A file called [CSV name here] which has all of the data collected from your participation, and a file named experimentDemographics.csv which has your demographic information enclosed.  Please send an email to us at [EMAIL ADDRESS HERE] "
                            "with the title being 'Completed Sensory Attenuation Experiment Data' along with the time and date of completion and make sure to attach both .csv files to that "
                            "the data can be used!  There is an identical copy of these instructions up on the website and in the README of the folder, in case you forget!  Thank you!"),
                      font=("Arial",12),
                      wraplength=720,
                      justify="center")
        text.pack()

        self.confirmButton=tk.Button(self, text="Complete Experiment and Close Window",width=35,command=self.convertDataToCSV)
        self.confirmButton.pack(pady=25)

        ###code to print the results and close the experiment window.  
    def convertDataToCSV(self):
        ### Both experime
        experimentData=self.master.resultsDF ### to pull full data file.
        demographicsData=self.master.demographicsDF

        ###conv to csv
        experimentData.to_csv('sensory_attenuation_results.csv',index=False)
        demographicsData.to_csv('sensory_attenuation_demographics_data.csv',index=False)
        

        windowsRoot=self.winfo_toplevel()

        ###Close out the window
        windowsRoot.destroy()
            
def main():
    flow=Experiment()
    flow.mainloop()

main()
