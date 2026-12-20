//
// ********************************************************************
// * License and Disclaimer                                           *
// *                                                                  *
// * The  Geant4 software  is  copyright of the Copyright Holders  of *
// * the Geant4 Collaboration.  It is provided  under  the terms  and *
// * conditions of the Geant4 Software License,  included in the file *
// * LICENSE and available at  http://cern.ch/geant4/license .  These *
// * include a list of copyright holders.                             *
// *                                                                  *
// * Neither the authors of this software system, nor their employing *
// * institutes,nor the agencies providing financial support for this *
// * work  make  any representation or  warranty, express or implied, *
// * regarding  this  software system or assume any liability for its *
// * use.  Please see the license in the file  LICENSE  and URL above *
// * for the full disclaimer and the limitation of liability.         *
// *                                                                  *
// * This  code  implementation is the result of  the  scientific and *
// * technical work of the GEANT4 collaboration.                      *
// * By using,  copying,  modifying or  distributing the software (or *
// * any work based  on the software)  you  agree  to acknowledge its *
// * use  in  resulting  scientific  publications,  and indicate your *
// * acceptance of all terms of the Geant4 Software license.          *
// ********************************************************************
//
//
/// \file DetectorConstruction.hh
/// \brief Definition of the DetectorConstruction class

#ifndef DetectorConstruction_h
#define DetectorConstruction_h 1

#include "G4VUserDetectorConstruction.hh"
#include "G4ThreeVector.hh"
#include "globals.hh"

class G4VPhysicalVolume;
class G4LogicalVolume;
class DetectorConstructionMessenger;

/// Detector construction class to define materials and geometry.

class DetectorConstruction : public G4VUserDetectorConstruction
{
  public:
    DetectorConstruction();
    virtual ~DetectorConstruction();

    virtual G4VPhysicalVolume* Construct();
    
    G4LogicalVolume* GetScoringVolume() const { return fScoringVolume; }

    void SetCrystalDimensions(const G4ThreeVector& dimensions);
    void SetCrystalPosition(const G4ThreeVector& position);

    void SetSiPMSide(G4double side);
    void SetSiPMThickness(G4double thickness);
    void SetSiPMPackageSide(G4double side);
    void SetSiPMFaceOffset(G4double offset);

    void SetReflectorThickness(G4double thickness);

  private:
    struct DetectorConfig
    {
        G4double scintWidth;
        G4double scintHeight;
        G4double scintLength;

        G4ThreeVector scintPosition;

        G4double SiPMSide;
        G4double SiPMThickness;
        G4double SiPMPackageSide;
        G4double SiPMFaceOffset;

        G4double reflectorThickness;
    };

    DetectorConfig fDetectorConfig;

    G4LogicalVolume* fScoringVolume;
    DetectorConstructionMessenger* fMessenger;
};

#endif

