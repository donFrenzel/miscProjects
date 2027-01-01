###|===============================|###
###|         psychGame v3          |###
###|Programmed by Don Frenzel, 2026|###
###|===============================|###

###Main Game file

###Imports
import pygame
import os
import time
import json # json for storing a game's locations. 
import random
import numpy as np
import pandas as pd ### Pandas for dataframe construction.

from pygame import gfxdraw
from pathlib import Path

###Import the selector file
from soundEstimatorTkinter import volumeSelectorWindow

### BIG TO DO'S:
### 1. Move barrier back and forth when touched. X 
### 2. Add possibility for the addition of new gamemodes. X
### 3. Add time trackers X
### 4. Collect time data, plus barrier hit counter (if possible) X
### 5. Collect wall collision datam X
### 6. Output to pandas dataframe that builds over consequtive tests. X
### 7. Integrate with existing script system. X
### 8. Figure out sound X
### 9. Figure out precise data output. X

### NEW TO DO:
### 1. Make it so that you're constantly moving right to left; once barrier hit, return to right side.  Goal stays in place, but blips briefly to show contact.  X
### 2. Implement general script from discord. X
### 3. Mode 2 (Moving goalline) X
### 4. Texture Finishline -> move finishline to the right and then add an extra rect to act as collision box.
### 5. Add Passive Modes; they take the recordings from the two that the volunteer already did the ones the volunteer already did. X (system now in place).  
### 6. Add recording for previous modes trials.
### 7. New meeting
### ===================================================================================================================================================================

### Init pygame
pygame.init()

### Define the window
class game1:
    def __init__(self):
        self.setDefaultConfig()

    def setDefaultConfig(self):
        ### Set the general default configurations for the canvas
        self.width=750
        self.height=750
        self.bg_color = (145,145,145) ###Use RGB Codes

        ### Set the fps, zoom level, and offset
        self.fps=120
        self.zoom=5
        self.offset=(0,0)

        ### This sets the default mouse position; make random position
        self.mouseLast=(0,0)
        
        ### This sets the mouse down state; is the mouse pressed or not?
        self.mouseDown = False

    ### Set the background color thru codes.  
    def background(self, rC, gC, bC):
        self.screen.fill((rC,gC,bC))

    def drawStatus(self):
        textFPS=self.text_font.render(f't={20.0:.5}', False, (0,0,0))
        textFRC=self.text_font.render(f'n={1000}', False, (0, 0, 0))
        self.screen.blit(textFPS, (0, 0))
        self.screen.blit(textFRC, (100, 0))

    def draw(self):
        ###Fill the background
        self.background(self.bg_color[0], self.bg_color[1], self.bg_color[2])
        #self.drawStatus()

    ### SHORT GUIDE HERE:
    ### =================
    ### For this particular loop, add a 'mode' input in which mode 0 is the basic one, mode 1 is single barrier, mode 2 is moving finish line for back-and-forth behavior, mode 3 will be fully automatic as a control.  
    ### Please note: Mode 0 is no walls, Mode 1 is stationary walls.  You may make additional modes in the future, but these exist only so that they may be called.
    ### Default mode is 0.
    ### TargRepeats is targeted number of repeats, i.e. how many times the finish line is touched before the sound is asked to be evalled.  10 is the default.
    ### soundVolume is the volume of the sound you wish to play, set it anywhere from 0.0->1.0, 0.5 is default
    ### soundfile is the actual sound file location, ideally as a file type.

    ### NOTES: 
    ### Have menu for sound estimation come up each time you connect the dot; single shot case where you hear one tone.  Active condition no barrier, active with barrier, nonactive.  One where you go back and forth 10 times.  Habituation.  

    ### Boop then estimate for both active types; 10x back and forths is one factor, another factor is 3 level; amt active control.  2 Passive; one with one without barrier. 2x4 design; sort of confusion matrix.  Data analysis potential.
    ### May be good to implement some data analysis/graph makers.

    ### 3 factors: Active v passive, barrier vs no barrier, single shot vs non single shot.  Control different loudnesses; equally within each condition.  Same num trials per loudness.  
    ### enter the new
    ### singleShot=0 -> after every targRepeats cycle, ask for a sound estimate.  If singleShot=1, then after every success, you'll be asked to measure the sound.

    ### Added isPassive to check whether or not the system is passive.  Will add a new one to check whether or not it should record the moves.
        # - Added recordMoves=0 as a default value.  In essence, if the moves of the player are to be recorded, they will be recorded into a file with a filename that is according.
        # - Added passiveFilename=None as a default value.  It is only for the stored nonpassive player moves for later reuse.  
        
    def gameLoop(self, mode=0, targRepeats=10, soundFileLoc='psychTestSound.mp3', soundVolume=0.5, singleShot=0, isPassive=0, recordMoves=0, passiveFilename=None, loop=None):
        ### If you want to add additional gamemodes, please add their identifying number to this list, otherwise it will not work. 
        validModes=[0,1,2]

        pygame.mixer.init() ###for sound fx
        
        ### Counters (per round)
        successCounter=0
        barrierCollCounter=0
        borderCollCounter=0

        ### For the small wait that exists between collision & general timing
        waitTime=0
        
        ### temporary results list; list of dicts.
        tempResults=[]        

        ### Raise error if the mode is nonexistant.
        if mode not in validModes:
            ###Error condition.
            raise TypeError(f"Expected mode entry to be from existing list of modes, got mode={mode} instead.")

        ### Raise an error if record is true and passiveFilename is not none.
        if recordMoves==1 and isPassive==1:
            raise TypeError(f"Recording moves and instituting passive mode is not allowed; got recordMoves={recordMoves} and isPassive={isPassive}.")

        ### Raise error if no file is provided for passive mode
        if isPassive==1 and passiveFilename is None:
            raise TypeError(f"Cannot run passive mode without a recording json file.")

        ### Raise error if the sound is not the expected type.  
        soundFilePath= Path(soundFileLoc)
        isWav=soundFilePath.suffix.lower() in (".wav",".mp3")
        
        if isWav==False:
            raise TypeError(f"Sound file provided is not of desired type, '.mp3' or '.wav'.  Please check before running")

        if soundVolume>1.0:
            raise TypeError(F"Sound Volume has been set too high.  Set it between 0.0 and 1.0.")

        finishSound=pygame.mixer.Sound(soundFilePath)

        ###get sound effect length
        finishSoundLen=int(finishSound.get_length()*1000) ### int sets it to milliseconds.

        ### PASSIVE MODE:  Check isPassive and that the replay file is not none.
        if isPassive==1:
            with open(passiveFilename,'r') as replayFile:
                replayFrames=json.load(replayFile)
            frameIndex=0
        ### FOR PASSIVE RECORDING, since passive is not on.  
        else:
            replayData=[]
            startingTime=pygame.time.get_ticks()

        self.screen=pygame.display.set_mode((self.width, self.height))
        ###set bounding box for movement
        screenRect=self.screen.get_rect()

        flags=pygame.SCALED
        pygame.display.flip()
        clock = pygame.time.Clock()
        pygame.font.init()
        self.text_font = pygame.font.SysFont('Console', 16)

        if singleShot:
            singleShotSoundEsts=[] ### define the list variable to hold the dictionaries for eventual concatenation

        ### Define player obj

        ### Note: Add spawn randomness
        playerStartY=random.randint(50,710) #For the y value between 40 and 720 just to even the playing field; spawn will be a little aways from the walls.

        ###Note: Need player to respawn when they hit any walls (EXCEPT FINISH LINE)

        box=pygame.Rect(700,playerStartY,40,40)
        held=False
        boxOffsetX=0
        boxOffsetY=0
        walls=[]
        
        ### Define barriers object instance.  They are nonmoving in this case.
        
        
        ### Check mode.  
        if mode==1 or mode==2:
            ### Implement wall gap changing feature; should always have a precise gap of 50, leaving a 10 pixel range; do this by changing the y height of the lower wall and the
            ### height of the upper wall; make sure the difference is always 50.
            wallUpperHeight=random.randint(75,675)
            wallLowerStart=wallUpperHeight+50
            wallLowerHeight=750-wallLowerStart
            
            wallUpper=pygame.Rect(325,0,100,wallUpperHeight)
            wallLower=pygame.Rect(325,wallLowerStart,100,wallLowerHeight) 
            walls=[wallUpper,wallLower]

        ### If you want to make extra objects for barriers in the code, I would recommend making an if statement here, where you add them to walls.  Their functionality will be linked
        ### to the original walls list code, so there will be collision detection for them already.  

        
        ### Define finish line object
        ### finishbox init parms:
        finishBoxX=0
        finishBoxY=0

        ###Def the finishline box.  MOVE THIS OVER FOR FINAL VERSION
        finishBox=pygame.Rect(0,0,50,750)

        ###Texture the finishbox
        finishBoxImage=pygame.image.load("finishLine3.png").convert()
        finishBoxImage=pygame.transform.scale(finishBoxImage, (finishBox.width,finishBox.height))

        ###
        finishLineReached=False
        
        ### Test only:
        font=pygame.font.SysFont('Arial',32)
        textSurface=font.render('CONGRATS!!!!',True, (255,255,255))


        ### Make sure it's running. 
        running = True

        ### Time var.  
        startTime=pygame.time.get_ticks()

        ### MAIN GAMELOOP
        while running:
            self.draw()
            currentTime=pygame.time.get_ticks() ### USED FOR BOTH TIME RECS AND FOR THE TIMESTAMPING OF RECORD JSON.

            ### Checks actively for the passive recording (if applicable) if the finishbox has been collided with.  
            passiveCollidedThisFrame=False
            
            for event in pygame.event.get():
                #### Quit program if window is closed
                if event.type == pygame.QUIT:
                    running = False
                    return False

                if not isPassive:    
                    ### Handle mouse events
                    if event.type == pygame.MOUSEBUTTONDOWN: ###If any mouse buttons are clicked/pressed.
                        ### If mouse button down
                        if event.button == 1:
                            #### Left click
                            x, y = pygame.mouse.get_pos()
                            x0, y0 = self.offset
                            self.mouseLast = (x-x0*self.zoom, y-y0*self.zoom)
                            self.mouseDown = True

                            ###Checks if player char is in line with everybody else
                            if box.collidepoint(event.pos):
                                held=True
                                mouseX,mouseY=event.pos
                                boxOffsetX=box.x-mouseX
                                boxOffsetY=box.y-mouseY
                            
                        if event.button == 4:
                            #### Mouse wheel up
                            self.zoom *=  (self.zoom**2+self.zoom/4+1) / (self.zoom**2+1)
                            
                        if event.button == 5:
                            ### Mouse wheel down
                            self.zoom *= (self.zoom**2+1) / (self.zoom**2+self.zoom/4+1)
                            
                    elif event.type == pygame.MOUSEMOTION and held is not False:
                        #### Drag the box with the miuse
                        if self.mouseDown and held==True:
                            mouseX,mouseY=pygame.mouse.get_pos()
                            targetX=mouseX+boxOffsetX
                            targetY=mouseY+boxOffsetY
                        
                            ### Add extra box collision here
                            ### Collision for X Axis with any barriers
                            changeX=targetX-box.x
                            box.x=targetX
                            for wall in walls:
                                if box.colliderect(wall):
                                    if changeX>0:
                                        box.right=wall.left
                                    if changeX<0:
                                        box.left=wall.right
                                    ### Increase counter
                                    barrierCollCounter+=1
                                    ###This accounts for split second; now teleport back to spawn
                                    ### Add an if statement checking the x location of the finish box; if it is on one side, make sure the player returns to the side they "started" from.
                                    if finishBox.x<375:
                                        box.x=710
                                    else:
                                        box.x=10
                                    #box.y=random.randint(40,720)
                                    ###Need force mouse release
                                    self.mouseDown=False
                                    

                            ### Collision for Y Axis with any barriers
                            changeY=targetY-box.y
                            box.y=targetY
                            for wall in walls:
                                if box.colliderect(wall):
                                    if changeY>0:
                                        box.bottom=wall.top
                                    if changeY<0:
                                        box.top=wall.bottom
                                    barrierCollCounter+=1
                                    if finishBox.x<375:
                                        box.x=710
                                    else:
                                        box.x=10 ### Only applicable in mode 1 if necessary.  
                                    #box.y=random.randint(40,720)
                                    self.mouseDown=False

                            
                            ### Finish line collision
                            if box.colliderect(finishBox) and finishLineReached==False: ###Reset gap. 
                                finishLineReached=True
                                passiveCollidedThisFrame=True    
                                ### Play sound effect from sound file.
                                ###Need wait duration: ~1 or 1/2 seconds.
                                finishSound.play()
                                if mode!=2:    
                                    box.x=700
                                    box.y=random.randint(50,710) ### Alternatively, if you want the respawn loc to be the same through the instance, set equal to playerStartY.
                                    self.mouseDown=False ### VERY IMPORTANT; make sure you keep this here.  
                                    
                                ### Collect time data
                                totalTimeSinceLast=(currentTime-startTime)/1000 ### Div by 1000 to get seconds from pure ticks
                                ### Reset timers + counters
                                startTime=currentTime #reset start time.
                                    
                                #trialTimeRecs.append(totalTimeSinceLast) ### and add it to the list. 
                                ### Record data into a row dictionary
                                singleTrialData={'mode':mode,
                                                 'single shot':singleShot,
                                                 'passive':isPassive,
                                                 'Trial Number':successCounter+1,
                                                 'Seconds Elapsed': round(totalTimeSinceLast,3),
                                                 'Number of Barrier Collisions': barrierCollCounter,
                                                 'Sound Length (ms)': finishSoundLen,
                                                 'Sound Volume (0-100)':soundVolume}
                                tempResults.append(singleTrialData) #append for later use 
                                
                                ###Playsound
                                ###Increase success counter.
                                successCounter+=1
                                barrierCollCounter=0
                                borderCollCounter=0

                                ### Reset gap in the wall.
                                if mode==1 or mode==2:
                                    newUpperHeight=random.randint(75,675)
                                    newLowerStart=newUpperHeight+50
                                    newLowerHeight=750-newLowerStart

                                    wallUpper.height=newUpperHeight
                                    wallLower.y=newLowerStart
                                    wallLower.height=newLowerHeight

                                ### Move the finish line back and forth
                                if mode==2:
                                    if finishLineReached and finishBox.x==0:
                                        finishBox.x=700
                                        finishLineReached=False
                                    
                                    elif finishLineReached and finishBox.x==700:
                                        finishBox.x=0
                                        finishLineReached=False
                                    self.mousedown=False
                                
                                                
                                ### Check to see if the targeted number of trials has been reached.  If so, boot the player out and onto the next portion of the script
                                #finishLineReached=False
                                if successCounter>=targRepeats:
                                    print(f"mode {mode} trials are over.  Move on to next portion.")
                                    pygame.time.delay(finishSoundLen+5) ### waits for the sound file to be done playing prior to quitting the stage.  
                                    running=False
                                    ###Check if single shot variable is a 1 or a zero.  If a 0, then it's only after every few
                                if mode!=2:
                                    finishLineReached=False
                                
                            ###Keeps it from going beyond the walls
                            box.clamp_ip(screenRect) 
                            
                    ### Check if the player unclicks.  
                    elif event.type == pygame.MOUSEBUTTONUP:
                        self.mouse_down = False
                        held=False

            ### Check whether or not it is recording moves, and record them in a json.  
            if recordMoves==1 and isPassive==0:
                ### Record frame snapshot information for use.  
                frameSnapshot={'timeMS':currentTime,
                            'boxX':box.x,
                            'boxY':box.y,
                            'finishX':finishBox.x,
                            'finishY':finishBox.y,
                            'wallUpperH': wallUpper.height if mode==1 else 0,
                            'wallLowerY': wallLower.y if mode==1 else 0,
                            'wallLowerH': wallLower.height if mode==1 else 0,
                            'collided':passiveCollidedThisFrame}
                
                replayData.append(frameSnapshot) ### Append to replay data for later jsonification
                    
            ### Run passive mode
            elif isPassive==1:
                ### Update every item that was updated in every frame exactly as it originally played out.  
                if frameIndex<len(replayFrames):
                    frame=replayFrames[frameIndex]
                    box.x=frame['boxX']
                    box.y=frame['boxY']
                    finishBox.x=frame['finishX']
                    finishBox.y=frame['finishY']

                    if mode==1 or mode==2:
                        wallUpper.height=frame['wallUpperH']
                        wallLower.y=frame['wallLowerY']
                        wallLower.height=frame['wallLowerH']

                    ### Checks if a collision occurs so that it can play the sound nice and proper.
                    if frame['collided']:
                        finishSound.play()
                        
                    frameIndex+=1 # advances the frame by one per tick.  Keeps with the frames per second.  
                else:
                    ### Allow for final sound to complete and then close.  
                    pygame.time.delay(finishSoundLen+5) 
                    running=False
                    
                    
            ###redraw the rectangle in its new position frame by frame and updat time and speeds, etc. 
            for wall in walls:
                pygame.draw.rect(self.screen,(100,0,100),wall)

            ###Draws and redraws finish Line true statement
            #if finishLineReached:
                #self.screen.blit(textSurface,(375,375))

            pygame.draw.rect(self.screen, (0,0,0),finishBox)
            self.screen.blit(finishBoxImage,finishBox)
            pygame.draw.rect(self.screen,(255, 0, 0),box)
            
            pygame.display.flip()
            clock.tick(self.fps)

        ### V. Important that this goes here.  Allows for the window to close upon the end of the game
        pygame.quit()

        ### Now append the results into a dataframe and output it
        modeResultsDataframe=pd.DataFrame(tempResults)

        ### Other results, specifically for the estimate values.  See if it can be concatenated on the side.
        ### PASSIVE RECORDING CONDITIONAL.  SWAP FILE NAME.        
        if recordMoves==1:
            ###DON'T WORRY ABOUT ISPASSIVE; ALREADY TAKEN CARE OF AS ERROR.
            if mode==0:
                if targRepeats==1:
                    jsonFilename='active_nobarrier_singleshot_recording'
                elif targRepeats>1:
                    jsonFilename='active_nobarrier_multishot_recording'
            else: #mode is 1; barriers
                if targRepeats==1:
                    jsonFilename='active_barrier_singleshot_recording'
                elif targRepeats>1:
                    jsonFilename='active_barrier_multishot_recording'

            ### For repeated trials where it is single shot, there may be many passively recorded files for single shot instances, so it is prudent to add a numbering system;
            ### they will always be numbered starting with 1. 
            fileRepeatCounter=1
            fileFound=True

            while fileFound==True:
                newFilename=jsonFilename+str(fileRepeatCounter)
                if Path(newFilename+'.json').is_file():
                    fileRepeatCounter+=1
                else:
                    fileFound=False
                    jsonFilename=newFilename
            ### Save data when game is finished, ready for export in the folder.  
            jsonFilename=jsonFilename+'.json'

            with open(jsonFilename,'w') as file:
                json.dump(replayData,file,indent=2)
        
        return modeResultsDataframe

if __name__=='__main__':
    g=game1()
    
    ### Presets
    gameMode=1
    numTrials=5
    audioFileName='mixkit-censorship-beep-1082.wav'
    soundVol=0.70
    singleShot=0
    isPassive=0
    recordMoves=1
    passiveFilename='active_barrier_multishot_recording1.json'
    ### To test: First run recordMoves=1, isPassive=0, and nothing in passiveFilename (keep singleshot=0 and gamemode=1 as is).  
    ###          Then run it with recordMoves=0,isPassive=0 and leave the other ones alone  Then use the same line but with passiveFilename being the one provided.
    ###          It should now run with your previous moves as inputs.
    
    resultsDF=g.gameLoop(gameMode,numTrials,audioFileName,soundVol,singleShot,isPassive,recordMoves)
    #resultsDF=g.gameLoop(gameMode,numTrials,audioFileName,soundVol,singleShot,isPassive,recordMoves,passiveFilename)
    print(resultsDF)
    ###Now call for the sound selector window
    #volumeSelector=volumeSelectorWindow(audioFileName)
    #estimatedVol=volumeSelector.run()/100

    #soundDiff=estimatedVol-soundVol ###Measure the absolute difference of the volume of the sound played vs how it was heard by the player.  

    ### Add extra data to the dataframe
    #resultsDF['Estimated Sound Volume']=estimatedVol
    #resultsDF['Difference between Sound Actual Volume and Estimated Volume']=soundDiff

    
    ### Print the full spreadsheet.  
    #with pd.option_context('display.max_rows', None, 'display.max_columns', None, 'display.width', None):
        #print(resultsDF)

    
