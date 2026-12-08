import argparse
import json
import pathlib

from BuildAddOn import GetPlatformName, PrepareLPXMLConverterFolder


def ParseArguments (description):
    parser = argparse.ArgumentParser (description = description)
    parser.add_argument ('languageCode', nargs = '?', help = 'Language code of the ACLib folder (R{languageCode}/ACLib). Default: defaultLanguage of the config file.')
    parser.add_argument ('-c', '--configFile', dest = 'configFile', required = False, help = 'JSON Configuration file. Default: config.json in the project root.')
    parser.add_argument ('-v', '--acVersion', dest = 'acVersion', required = False, help = 'Archicad version of LP_XMLConverter. Default: acVersion of the config file.')
    parser.add_argument ('-d', '--devKitPath', dest = 'devKitPath', required = False, help = 'Path to local APIDevKit')
    parser.add_argument ('-x', '--lpXMLConverterPath', dest = 'lpXMLConverterPath', required = False, help = 'Path to local LP_XMLConverter')
    return parser.parse_args ()


def GetLPXMLConverterExecutable (lpXMLConverterFolder):
    lpXMLConverterFolder = pathlib.Path (lpXMLConverterFolder)
    if GetPlatformName () == 'WIN':
        return lpXMLConverterFolder / 'LP_XMLConverter.exe'
    xmlConverterApp = lpXMLConverterFolder / 'LP_XMLConverter.app'
    if xmlConverterApp.exists ():
        return xmlConverterApp / 'Contents' / 'MacOS' / 'LP_XMLConverter'
    return lpXMLConverterFolder / 'LP_XMLConverter'


# Resolves the project root, ACLib folder and LP_XMLConverter the same way as BuildAddOn.py
def PrepareACLib (args):
    projectRoot = pathlib.Path (__file__).absolute ().parent.parent

    configPath = pathlib.Path (args.configFile) if args.configFile else projectRoot / 'config.json'
    if not configPath.is_file ():
        raise Exception (f'Config file not found: {configPath}')
    with open (configPath, 'r') as configFile:
        configData = json.load (configFile)

    languageCode = (args.languageCode or configData['defaultLanguage']).upper ()
    aclibFolder = projectRoot / f'R{languageCode}' / 'ACLib'
    if not aclibFolder.is_dir ():
        return [projectRoot, aclibFolder, None]

    if args.acVersion:
        acVersion = args.acVersion
    else:
        acVersionList = configData.get ('acVersion')
        if isinstance (acVersionList, str):
            acVersionList = [acVersionList]
        if not acVersionList or len (acVersionList) != 1:
            raise Exception ('Archicad version must be given with --acVersion if the config does not contain exactly one acVersion!')
        acVersion = str (acVersionList[0])

    if args.lpXMLConverterPath:
        lpXMLConverterFolder = pathlib.Path (args.lpXMLConverterPath)
        if not lpXMLConverterFolder.is_dir ():
            raise Exception (f'{lpXMLConverterFolder} is not a directory!')
    else:
        if args.devKitPath:
            devKitFolder = pathlib.Path (args.devKitPath)
            if not devKitFolder.is_dir ():
                raise Exception (f'{devKitFolder} is not a directory!')
        else:
            devKitFolder = projectRoot / 'Build' / 'DevKit' / f'APIDevKit-{acVersion}'

        with open (pathlib.Path (__file__).absolute ().parent / 'APIDevKitLinks.json', 'r') as devKitDataFile:
            devKitData = json.load (devKitDataFile)
        lpXMLConverterFolder = PrepareLPXMLConverterFolder (devKitData, GetPlatformName (), acVersion, devKitFolder)

    converterPath = GetLPXMLConverterExecutable (lpXMLConverterFolder)
    if not converterPath.exists ():
        raise Exception (f'LP_XMLConverter not found: {converterPath}. Use --lpXMLConverterPath to set a local LP_XMLConverter folder.')

    return [projectRoot, aclibFolder, converterPath]
