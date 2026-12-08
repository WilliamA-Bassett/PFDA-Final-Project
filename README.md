# Chainlinked

## Demo Video
https://youtu.be/Cv33BwynT7M

## Repository
https://github.com/WilliamA-Bassett/PFDA-Final-Project

## Description

A Snake-like puzzle game where you play as a yellow chain ball collecting shiny collectables in order to make your chain tail grow and progress through each level, with eight unique levels in total.

- src folder
    - Graphics
        - Contains graphics for the player, the chains, the collectables, and the tiles of each level.
        - Formatted as spr_XXXX.png
    - Levels
        - JSON files that contain all the data for each level.
        - Formatted as level_X.json
    - Project
        - The Python file that runs the project.

## Directions

- Use the arrow keys to move left or right in the direction you're facing as you move foward.
- Collect all ten collectables to move on to the next level.
- Avoid hitting walls and your own tail, or else you die.

## Special Features

- Semiwalls
    - Acts as a wall only if you hit them in the direction they're facing.
    - Lets you pass through otherwise.
    - Appears as thin orange walls.

- Portals
    - Four colors of portals exist; red, yellow, green, blue
    - Going through one automatically teleports you to the other portal of its corresponding color.
    - Appears as oulined boxes.