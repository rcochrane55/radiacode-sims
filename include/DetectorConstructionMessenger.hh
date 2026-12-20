#ifndef DetectorConstructionMessenger_h
#define DetectorConstructionMessenger_h

#include "G4UImessenger.hh"

class DetectorConstruction;
class G4UIdirectory;
class G4UIcommand;
class G4UIcmdWith3VectorAndUnit;
class G4UIcmdWithADoubleAndUnit;

class DetectorConstructionMessenger : public G4UImessenger
{
public:
    explicit DetectorConstructionMessenger(DetectorConstruction* detector);
    ~DetectorConstructionMessenger() override;

    void SetNewValue(G4UIcommand* command, G4String newValue) override;

private:
    DetectorConstruction* fDetector;
    G4UIdirectory* fDetectorDirectory;
    G4UIcmdWith3VectorAndUnit* fCrystalDimensionsCmd;
    G4UIcmdWith3VectorAndUnit* fCrystalPositionCmd;

    G4UIcmdWithADoubleAndUnit* fSiPMSideCmd;
    G4UIcmdWithADoubleAndUnit* fSiPMThicknessCmd;
    G4UIcmdWithADoubleAndUnit* fSiPMPackageSideCmd;
    G4UIcmdWithADoubleAndUnit* fSiPMFaceOffsetCmd;

    G4UIcmdWithADoubleAndUnit* fReflectorThicknessCmd;
};

#endif