### File for various windows in the experiment for use in the general script
import tkinter as tk

### Primary Experiment Script Object
class Experiment(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Experiment")
        self.geometry("750x750")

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

    ### Create function to switch to the demographics collection window
    def showDemosWindow(self):
        self.switchFrame(demographicsWindow)
            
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
            height=4
            )
        title.pack()

        ### Introductory Paragraph
        intro = tk.Label(
            self, 
            text = "You will be asked to answer a few questions about your demographics, and will be asked to complete a few simple tasks.",
            font = ("Arial", 12),
            wraplength=720,
            justify="center"
            )
        intro.pack(padx=20,pady=10,anchor="w")

        ### Continue Button
        self.continueButton=tk.Button(self,text="Continue",width=12,command=master.showDemosWindow)
        self.continueButton.pack()

### Object class for the demographics window
class demographicsWindow(tk.Frame):
    pass


def main():
    flow=Experiment()
    flow.mainloop()

main()
