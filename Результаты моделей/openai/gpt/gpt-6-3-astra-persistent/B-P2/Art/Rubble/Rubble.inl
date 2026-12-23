#pragma once
// Original 3D debris in centimeters. Include after the EStuff declaration.
// Pile origins lie on the ground. Loose pieces turn about their centroid.
namespace BWRubble
{
    struct FDebris
    {
        const TCHAR* Name;
        FVector Size;
        EStuff Surface;
        float Radius;
    };
    constexpr int PileCount=8;
    inline const FDebris Piles[PileCount]={
        {TEXT("RubbleSlab"),FVector(278.94,216.64,58.16),EStuff::Concrete,150.4f},
        {TEXT("RubbleBeam"),FVector(318.51,181.55,63.00),EStuff::Concrete,161.6f},
        {TEXT("RubbleBrick"),FVector(297.94,220.17,42.85),EStuff::Plaster,156.3f},
        {TEXT("RubbleStone"),FVector(278.06,223.53,45.86),EStuff::Stone,154.5f},
        {TEXT("RubbleTile"),FVector(290.03,219.86,35.78),EStuff::Roof,151.9f},
        {TEXT("RubbleWood"),FVector(329.19,192.93,49.39),EStuff::Timber,167.8f},
        {TEXT("RubbleSheet"),FVector(320.01,201.24,49.28),EStuff::Metal,165.5f},
        {TEXT("RubbleSpar"),FVector(288.26,183.95,61.48),EStuff::Metal,146.3f},
    };
    constexpr int ChunkCount=14;
    inline const FDebris Chunks[ChunkCount]={
        {TEXT("RubblePebble"),FVector(11.22,8.22,6.37),EStuff::Concrete,7.0f},
        {TEXT("RubbleBlock"),FVector(24.92,18.63,15.52),EStuff::Concrete,14.5f},
        {TEXT("RubbleSpall"),FVector(36.70,28.34,9.29),EStuff::Concrete,20.2f},
        {TEXT("RubbleRod"),FVector(51.73,16.70,12.77),EStuff::Concrete,34.5f},
        {TEXT("RubbleHalfBrick"),FVector(19.00,14.40,11.20),EStuff::Plaster,13.7f},
        {TEXT("RubbleStucco"),FVector(32.56,21.19,3.92),EStuff::Plaster,17.8f},
        {TEXT("RubbleAshlar"),FVector(35.61,25.54,17.88),EStuff::Stone,21.3f},
        {TEXT("RubbleSherd"),FVector(15.28,10.00,4.25),EStuff::Roof,9.7f},
        {TEXT("RubblePantile"),FVector(39.17,21.00,9.64),EStuff::Roof,23.0f},
        {TEXT("RubbleSplinter"),FVector(33.18,6.40,4.00),EStuff::Timber,20.0f},
        {TEXT("RubbleLath"),FVector(49.88,11.30,11.17),EStuff::Timber,27.4f},
        {TEXT("RubbleChannel"),FVector(44.15,9.29,17.68),EStuff::Metal,23.9f},
        {TEXT("RubbleTin"),FVector(26.47,15.68,12.30),EStuff::Metal,16.9f},
        {TEXT("RubbleClad"),FVector(49.42,29.12,14.61),EStuff::Metal,29.4f},
    };
}
