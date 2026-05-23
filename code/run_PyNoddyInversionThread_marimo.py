import marimo

__generated_with = "0.23.6"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Tutorial Video
    """)
    return


@app.cell
def _(mo):
    # run this cell to see a short tutorial (click on the cell and then on "run" on top, or click shift+enter)
    # Define your parameters
    mo.Html(
        """
        <iframe 
            width="700" 
            height="315" 
            src="https://www.youtube-nocookie.com/embed/4G96tvPfIiY" 
            title="YouTube video player" 
            frameborder="0" 
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" 
            referrerpolicy="strict-origin-when-cross-origin"
            allowfullscreen>
        </iframe>
        """
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Setup
    """)
    return


@app.cell
def _():
    # some imports
    import sys
    import os
    import MCMC_Noddy as mcmc
    import GA_Noddy as GA
    import PSO_basic as PSO
    import NSGA_Noddy as NSGA
    import glob
    import vedo as vtkP
    import pandas as pd
    import re
    import plot3d_util as plt3d
    import logging
    import sys
    sys.path.append(os.path.expanduser("~/bab"))
    logging.getLogger("k3d").setLevel(logging.WARNING)
    # 3D plotting utilities
    from scipy.spatial import Delaunay
    folder = os.path.dirname(os.path.abspath(__file__))
    os.chdir(folder)
    noddyEXE = folder + '/noddy_linux.exe'
    strV = 'chmod 777 ' + noddyEXE
    # give correct permissions to the executable
    os.system(strV);
    return Delaunay, GA, NSGA, glob, mcmc, os, pd, plt3d, re, vtkP


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # View some example models from past inversions
    """)
    return


@app.cell
def _(Delaunay, mo, pd, plt3d, vtkP):
    import html

    # 1. SETUP PLOTTER
    vtkP.settings.default_backend = 'k3d'
    _cubesize = 100

    # (Note: The first two variables will be ignored since the third overwrites them)
    file = 'Example_models/His_1553_G_16_Err_455.his'
    file = 'Example_models/His_4375_G_195_Err_459.his'
    file = 'Example_models/His_4135_G_225_Err_472.his'

    _plot = vtkP.Plotter(axes=1, bg='white', interactive=1)
    plt3d.plot_3d_model(file, _cubesize, _plot, xy_origin=[316448, 4379166, -2700])


    # 2. TERRAIN SURFACE
    _landSurfacePD = pd.read_csv('Data/TopographyNew2.csv')
    _landSurfacePD = _landSurfacePD[['X', 'Y', 'rvalue_1']].values
    _tri = Delaunay(_landSurfacePD[:, 0:2])
    _landSurface = vtkP.Mesh([_landSurfacePD, _tri.simplices])
    _zvals = _landSurface.points[:, 2]

    # FIX A: Modern colormap syntax
    _landSurface.cmap('terrain', _zvals, vmin=1000)
    _landSurface.name = 'Land Surface'

    # FIX B: Stateful addition instead of '+'
    _plot.add(_landSurface)


    # 3. WELL PATHS
    _wells = pd.read_csv('Data/AllWellPathsData.csv')
    _well_names = pd.unique(_wells['WellName'])

    for _wn in _well_names:
        _filterWN = _wells['WellName'] == _wn
        _well = _wells[_filterWN]
        _well = _well[['Xm', 'Ym', 'Zm']].values

        _Well = vtkP.Line(_well).color('red').lw(4)
        _Well.name = _wn

        # FIX B: Stateful addition instead of '+'
        _plot.add(_Well)

        # FIX C: Modern flagpost syntax
        _plot.add(_Well.flagpost(_wn))

    _plot.export("my_model.html");

    # Force Marimo to read the raw HTML file and render it
    with open("my_model.html", "r", encoding="utf-8") as f:
        raw_html = f.read();

    # 2. Escape the HTML so the internal quotes don't break the iframe
    escaped_html = html.escape(raw_html);

    # 3. Render it! (Notice we use double quotes for srcdoc="...")
    mo.Html(f'<iframe srcdoc="{escaped_html}" width="100%" height="700px" style="border:none;"></iframe>')
    return (html,)


@app.cell
def _(os):
    print("Your file was saved here:")
    print(os.path.join(os.getcwd(), "my_geology_model.html"))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 1. Choose hyper parameters (don't be frightened - you can just run this and keep them all at default!)
    """)
    return


@app.cell
def _():
    HyperParameters = {}

    # what optimisation method are you using?
    # choose from ['MCMC', 'GA', 'NSGA', 'Annealing']
    HyperParameters['OptimMethod']='GA'

    # The number of faults in the model ::: (integer) :::
    # If less than 6, then it's a pre configured scenario
    HyperParameters['ScenarioNum'] = 18

    # how to shift the geophysical data to be similar to 
    # simulation values ['Median Datum Shift', 'Median Const Datum Shift']
    HyperParameters['SimulationShiftType'] = 'Median Datum Shift'

    # how to normalize each data type before combining them ::: ['MedianInitialRounds', 'Given']
    HyperParameters['DatNormMethod'] = 'Given'
    # you can also preconfigure what is the beginning error level for each datatype as follows. 
    # this is used only if provided "given" in above option
    HyperParameters['DatNormCoef'] = {'Grav': 2.4, 'Tracer': 1.0, 
                            'FaultMarkers': 500, 'GT': 315, 'Mag':300}

    # In the MCMC and annealing method. Whether to have a multiplier on the 
    # stepping size based on the error level. step = (Multiplier)*(error btwn 0-1)*perturbation 
    # ::: ['LinearErrorBased', 'None']
    HyperParameters['ExplorationRate'] = 'LinearErrorBased'
    HyperParameters['SteppingSizeMult'] = 1/0.9

    # Is the error calculated based on mismatch for all observed data from the whole model [Global], 
    # or only data points that are local/around the location of the parameter/fault [Local]. 
    HyperParameters['ErrorType'] = 'Global'

    # If you choose "Local", then how often should you update what ares
    # is considered local for every parameter (update once or many times)? :::['Once', 'Many']
    HyperParameters['parameters']= 'Many'
    # The local radius is calculated by taking the fault length, and this radius can be multiplied by a value. ::: [1, 2.5]
    HyperParameters['localWeightRadiusMult']= 1.5
    # after how many rounds update the area designated as local? and every how many rounds recalculate?
    HyperParameters['StartUpdateLocalWeight']= 45
    HyperParameters['localWeightRadiusMult']= 35

    # The norm used for the optimisation ::: ['L1', 'L2', 'Lhalf']
    HyperParameters['ErrorNorm'] = 'L1'

    # For MCMC and annealing, should you set the initial rounds as exploratory, 
    # without any optimisation/search/update
    HyperParameters['ExplorationStage'] = 'Explore'
    # The number of exploration rounds ::: integer
    HyperParameters['nExploreRuns'] = 5

    # What is the normalization constant in the MCMC (std of the error)? 
    # It can be set to achieve a certain acceptance rate, for example.
    #::: ['Track Acceptance', 'Error must decrease', 'Const diff']
    HyperParameters['AcceptProbType'] = 'Track Acceptance'
    # If you want to have a target acceptance, that what is the goal? ::: range(0,1)
    HyperParameters['AcceptanceGoal'] = 0.2
    # If you want a constant number, set it here
    HyperParameters['ConstNormFactor'] = 0.01

    # cube size for the model
    HyperParameters['cubesize'] = 150

    # What is the largest amount the faults can move from their original placed location
    HyperParameters['GlobalMoveEachDir'] = 700
    # What is the std of the step size for this movement?
    HyperParameters['XYZ_Axes_StepStd'] = 100
    # Std for the step size of the fault dip
    HyperParameters['Dip_StepStd'] = 3
    # Std for the step size of the fault slip
    HyperParameters['Slip_StepStd'] = 70
    # Std for the step size of the fault dip direction
    HyperParameters['DipDirection_StepStd'] = 7
    # The ratio between fault length to fault slip
    HyperParameters['SlipParam'] = 0.1

    # Maximum range of the stratigraphy rotation
    HyperParameters['AzimuthMoveEachDirection'] = 5
    # Maximum change in dip
    HyperParameters['DipMoveEachDirection'] = 35
    # Maximum shrinking/expanding of fault amplitude
    HyperParameters['AmplitudeRatioChange'] = 0.15

    HyperParameters['AxisRatioChange'] = 0.1

    # The maximum misfit error per fault marker (otherwise can be inf)
    HyperParameters['MaxFaultMarkerError'] = 525

    HyperParameters['MO_WeightingMethod'] = 'Proportions'
    HyperParameters['MCMC_SwitchWeightFreq'] = 20

    HyperParameters['thread_num'] = 0        
    # don't do the toy run
    HyperParameters['Toy']=False

    # do you want some extra output
    HyperParameters['verbose']=True

    # where to output results
    HyperParameters['BaseFolder']='Combo_Scratch'

    HyperParameters['DataTypes'] = ['Grav', 'Mag', 'GT', 'FaultMarkers','Tracer']

    # origin of the model
    HyperParameters['xy_origin']=[316448, 4379166, -2700]

    # extent of the model
    HyperParameters['xy_extent'] = [8850, 9000,3900]

    # index of the granite layer
    HyperParameters['graniteIdx'] = 4

    # is this a Windows computer? (you are probably running this using binder on the server, which is linux)
    HyperParameters['Windows'] = False

    # are you running this from a jupyter notebook? or your terminal
    HyperParameters['jupyter'] = True

    # Simulated annealing
    HyperParameters['AcceptProbType'] = 'Annealing'

    # Annealing: what is the initial temperature? ::: [0.001, 0.025]
    HyperParameters['InitialTemperature'] = 0.007
    # Annealing: what is the ReductionRate? ::: [0.95, 0.999]
    HyperParameters['ReductionRate'] = 0.965

    # how much weight to give to each data type? (multi objective)
    # equal? randomly set the proportions? all weight to single data type, but switch around every few rounds?
    # ::: ['Proportions', 'Extreme', 'Equal']
    HyperParameters['MO_WeightingMethod'] = 'Equal'
    # if "extreme", every how many rounds switch the weights? ::: integer
    HyperParameters['MO_SwitchWeightFreq'] = 2
    # rounds are shorter for MCMC, so can have more rounds before switching
    HyperParameters['MCMC_SwitchWeightFreq'] = 20

    # Genetic algorithms parameters (incl. NSGA)
    # #########################################

    # number of individuals/models in the population ::: [25, 80]
    HyperParameters['npop'] = 35

    # what is the selection method? ::: ['selTournament', 'selStochasticUniversalSampling', 'selRoulette']
    HyperParameters['SelectionMethod'] = 'selTournament'
    # what is the tournament size? ::: [4,12]
    HyperParameters['TournamentSize'] = 5

    # what is the mating method? ::: ['cxTwoPoint','cxOnePoint','cxUniform']
    HyperParameters['MatingMethodGlobal'] = 'cxTwoPoint'

    # what is the mating method for a local formulation? ::: ['cxOnePointLocal','cxTwoPointLocal', 'cxLocalErrorPropExchange']
    HyperParameters['MatingMethodLocal'] = 'cxLocalErrorPropExchange'

    # parameter used in the mating algorithms ::: [0.6, 1] 
    HyperParameters['MatingSwapRange'] = 0.7

    # parameter used in the mating algorithm cxUniform ::: [0.3, 0.7]
    HyperParameters['MatingSwapProb'] = 0.4

    # What is the mating probability ::: [0.6, 1] or [0-1] in general
    HyperParameters['IndMatingProb'] = 0.9

    # what is the mutating method? ::: ['mutPolynomialBounded', 'mutGaussian', 'mutUniformFloat']
    HyperParameters['MutatingMethod'] = 'mutPolynomialBounded'

    # parameter used in the algorithm mutPolynomialBounded ::: [80, 120]
    HyperParameters['Eta'] = 100

    # What is the individual mutating probability ::: [0.2, 0.4] or [0-1] in general
    HyperParameters['IndMutatingProb'] = 0.3
    HyperParameters['PbMutateParameter'] = 0.25

    HyperParameters['LocalWeightsMode'] = 'na'
    return (HyperParameters,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 2. Run and view results every x times (x=output image frequency)
    """)
    return


@app.cell
def _(GA, HyperParameters, NSGA, mcmc):
    # how many runs (besides the exploration runs if doing MCMC/annealing)
    HyperParameters['nruns']=10
    # output image every X iterations
    HyperParameters['OutputImageFreq']=1 
    # what optimisation method?
    # choose from ['MCMC', 'GA', 'NSGA', 'Annealing']
    HyperParameters['OptimMethod']='Annealing'

    if(HyperParameters['OptimMethod']=='MCMC'):
        mcmc.MCMC_Noddy(HyperParameters)        
    elif(HyperParameters['OptimMethod']=='GA'):
        HyperParameters['ngen']=int(HyperParameters['nruns']/HyperParameters['npop'])
        HyperParameters['OutputImageFreq'] = 1        
        GA.GA_Noddy(HyperParameters)            
    elif(HyperParameters['OptimMethod']=='Annealing'):
        mcmc.MCMC_Noddy(HyperParameters)                    
    elif(HyperParameters['OptimMethod']=='NSGA'):
        HyperParameters['ngen']=int(HyperParameters['nruns']/HyperParameters['npop'])
        HyperParameters['OutputImageFreq'] = 1        
        NSGA.NSGA2_Noddy(HyperParameters)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 3. Create a gif showing inversion progression
    """)
    return


@app.cell
def _(HyperParameters, glob, os):
    from PIL import Image
    from tkinter import Tcl
    frames = []
    folder_1 = os.getcwd() + '/Combo_Scratch/Thread' + str(HyperParameters['thread_num']) + '/VisualInspection/'
    imgs = sorted(glob.glob(folder_1 + '*.png'))
    imgs2 = Tcl().call('lsort', '-dict', imgs)
    for _i in imgs2:
        try:
            new_frame = Image.open(_i)
            new_frame.load()  # Force load to catch truncated images immediately
            frames.append(new_frame)
        except OSError as e:
            print(f"Skipping corrupted image {_i}: {e}")
            
    if len(frames) > 0:
        frames[0].save(folder_1 + 'inversion_iterations.gif', format='GIF', append_images=frames[1:], save_all=True, duration=500, loop=2)
    else:
        print("No valid images found to create GIF.")
    return (folder_1,)


@app.cell
def _(folder_1):
    folder_1
    return


@app.cell
def _(folder_1, mo):
    mo.image(folder_1 + 'inversion_iterations.gif')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 4. Find the model with least error
    """)
    return


@app.cell
def _(HyperParameters, glob, os, re):
    def GetIterationNumFromFile(file):
        result = re.search('G_(.*)_Err', file)
        return int(result.group(1))

    def GetErrFromFile(file):
        result = re.search('Err_(.*).his', file)
        return float(result.group(1))
    folder_2 = os.getcwd() + '/Combo_Scratch/Thread' + str(HyperParameters['thread_num']) + '/HistoryFileInspection/'
    files = glob.glob(folder_2 + '*.his')
    nFiles = len(files)
    MasterFileList = []
    ErrV = 1000000.0
    bestIter = 0
    for _i in range(nFiles):
        file_i = files[_i]
        print('reading: ' + file_i)
        Err = GetErrFromFile(file_i)
        Iter = GetIterationNumFromFile(file_i)
        if Err < ErrV:
            ErrV = Err
            bestIter = Iter
            best_model_file = file_i
        print('best file is: ' + best_model_file)
    return (best_model_file,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # 5. Plot in 3D
    """)
    return


@app.cell
def _(Delaunay, best_model_file, html, mo, pd, plt3d, vtkP):
    _cubesize = 100
    _plot = vtkP.Plotter(axes=1, bg='white', interactive=1)
    plt3d.plot_3d_model(best_model_file, _cubesize, _plot, xy_origin=[316448, 4379166, -2700])

    # 2. TERRAIN SURFACE
    _landSurfacePD = pd.read_csv('Data/TopographyNew2.csv')
    _landSurfacePD = _landSurfacePD[['X', 'Y', 'rvalue_1']].values
    _tri = Delaunay(_landSurfacePD[:, 0:2])
    _landSurface = vtkP.Mesh([_landSurfacePD, _tri.simplices])
    _zvals = _landSurface.points[:, 2]

    # FIX A: Modern colormap syntax (replaces .pointColors)
    _landSurface.cmap('terrain', _zvals, vmin=1000)
    _landSurface.name = 'Land Surface'

    # FIX B: Stateful addition instead of '+'
    _plot.add(_landSurface)


    # 3. WELL PATHS
    _wells = pd.read_csv('Data/AllWellPathsData.csv')
    _well_names = pd.unique(_wells['WellName'])

    for _wn in _well_names:
        _filterWN = _wells['WellName'] == _wn
        _well = _wells[_filterWN]
        _well = _well[['Xm', 'Ym', 'Zm']].values

        _Well = vtkP.Line(_well).color('red').lw(4)
        _Well.name = _wn

        # FIX B: Stateful addition instead of '+'
        _plot.add(_Well)

        # FIX C: Modern flagpost syntax (replaces .flag())
        _plot.add(_Well.flagpost(_wn))


    # 4. MARIMO EXPORT & RENDER
    _plot.export("my_model.html")

    # Read the raw HTML file
    with open("my_model.html", "r", encoding="utf-8") as _f:
        _raw_html = _f.read()

    # Escape the HTML so it safely populates the srcdoc without string breaking
    _escaped_html = html.escape(_raw_html)

    # Render seamlessly within the Marimo environment
    mo.Html(f'<iframe srcdoc="{_escaped_html}" width="100%" height="700px" style="border:none;"></iframe>')
    return


if __name__ == "__main__":
    app.run()
