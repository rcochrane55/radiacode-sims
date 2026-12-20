#include "DetectorConstructionMessenger.hh"
#include "DetectorConstruction.hh"

#include "G4UIdirectory.hh"
#include "G4UIcommand.hh"
#include "G4UIcmdWith3VectorAndUnit.hh"
#include "G4UIcmdWithADoubleAndUnit.hh"
#include "G4SystemOfUnits.hh"
#include "G4StateManager.hh"

DetectorConstructionMessenger::DetectorConstructionMessenger(
    DetectorConstruction* detector)
    : fDetector(detector)
{
    fDetectorDirectory = new G4UIdirectory("/detector/");
    fDetectorDirectory->SetGuidance("Detector configuration commands.");

    //crystal dimensions
    fCrystalDimensionsCmd = new G4UIcmdWith3VectorAndUnit("/detector/crystalDimensions", this);
    fCrystalDimensionsCmd->SetGuidance("Set crystal dimensions (X Y Z).");
    fCrystalDimensionsCmd->SetUnitCategory("Length");
    fCrystalDimensionsCmd->SetDefaultUnit("mm");
    fCrystalDimensionsCmd->AvailableForStates(G4State_PreInit);

    //crystal position
    fCrystalPositionCmd = new G4UIcmdWith3VectorAndUnit("/detector/crystalPosition", this);
    fCrystalPositionCmd->SetGuidance("Set crystal position (X Y Z).");
    fCrystalPositionCmd->SetUnitCategory("Length");
    fCrystalPositionCmd->SetDefaultUnit("mm");
    fCrystalPositionCmd->AvailableForStates(G4State_PreInit);

    //SiPM active area side length
    fSiPMSideCmd = new G4UIcmdWithADoubleAndUnit("/detector/siPMSide", this);
    fSiPMSideCmd->SetGuidance("Set SiPM active area side length.");
    fSiPMSideCmd->SetUnitCategory("Length");
    fSiPMSideCmd->SetDefaultUnit("mm");
    fSiPMSideCmd->AvailableForStates(G4State_PreInit);

    // SiPM thickness
    fSiPMThicknessCmd = new G4UIcmdWithADoubleAndUnit("/detector/siPMThickness", this);
    fSiPMThicknessCmd->SetGuidance("Set SiPM thickness.");
    fSiPMThicknessCmd->SetUnitCategory("Length");
    fSiPMThicknessCmd->SetDefaultUnit("mm");
    fSiPMThicknessCmd->AvailableForStates(G4State_PreInit);

    // SiPM package side length
    fSiPMPackageSideCmd = new G4UIcmdWithADoubleAndUnit("/detector/siPMPackageSide", this);
    fSiPMPackageSideCmd->SetGuidance("Set SiPM package side length.");
    fSiPMPackageSideCmd->SetUnitCategory("Length");
    fSiPMPackageSideCmd->SetDefaultUnit("mm");
    fSiPMPackageSideCmd->AvailableForStates(G4State_PreInit);

    // SiPM face offset
    fSiPMFaceOffsetCmd = new G4UIcmdWithADoubleAndUnit("/detector/siPMFaceOffset", this);
    fSiPMFaceOffsetCmd->SetGuidance("Set SiPM face offset along Z.");
    fSiPMFaceOffsetCmd->SetUnitCategory("Length");
    fSiPMFaceOffsetCmd->SetDefaultUnit("mm");
    fSiPMFaceOffsetCmd->AvailableForStates(G4State_PreInit);

    // Reflector thickness
    fReflectorThicknessCmd = new G4UIcmdWithADoubleAndUnit("/detector/reflectorThickness", this);
    fReflectorThicknessCmd->SetGuidance("Set reflector thickness.");
    fReflectorThicknessCmd->SetUnitCategory("Length");
    fReflectorThicknessCmd->SetDefaultUnit("mm");
    fReflectorThicknessCmd->AvailableForStates(G4State_PreInit);
}

DetectorConstructionMessenger::~DetectorConstructionMessenger()
{
    delete fCrystalDimensionsCmd;
    delete fCrystalPositionCmd;

    delete fSiPMSideCmd;
    delete fSiPMThicknessCmd;
    delete fSiPMPackageSideCmd;
    delete fSiPMFaceOffsetCmd;

    delete fReflectorThicknessCmd;

    delete fDetectorDirectory;
}

void DetectorConstructionMessenger::SetNewValue(G4UIcommand* command, G4String newValue)
{
    if (command == fCrystalDimensionsCmd)
    {
        fDetector->SetCrystalDimensions(
            fCrystalDimensionsCmd->GetNew3VectorValue(newValue));
    }
    else if (command == fCrystalPositionCmd)
    {
        fDetector->SetCrystalPosition(
            fCrystalPositionCmd->GetNew3VectorValue(newValue));
    }
    else if (command == fSiPMSideCmd)
    {
        fDetector->SetSiPMSide(
            fSiPMSideCmd->GetNewDoubleValue(newValue));
    }
    else if (command == fSiPMThicknessCmd)
    {
        fDetector->SetSiPMThickness(
            fSiPMThicknessCmd->GetNewDoubleValue(newValue));
    }
    else if (command == fSiPMPackageSideCmd)
    {
        fDetector->SetSiPMPackageSide(
            fSiPMPackageSideCmd->GetNewDoubleValue(newValue));
    }
    else if (command == fSiPMFaceOffsetCmd)
    {
        fDetector->SetSiPMFaceOffset(
            fSiPMFaceOffsetCmd->GetNewDoubleValue(newValue));
    }
    else if (command == fReflectorThicknessCmd)
    {
        fDetector->SetReflectorThickness(
            fReflectorThicknessCmd->GetNewDoubleValue(newValue));
    }
}