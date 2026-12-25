# Reading and changing the running game

*Last reviewed: 2026-12-26.*

For projects that run the original program, by interpreter, JIT or recompilation, and can read its memory. Learned in [bomb2k5](https://github.com/VFansss/bomb2k5) (*Smart Bomb*, PSP) unless another source is named: one game, but nothing here depends on the console. Its code is on the branch `feature/bring-up` until the first release reaches `master`.

Addresses hold for one edition. Check the expected bytes before installing any hook: see [player-files.md](player-files.md#which-edition-is-it).

- [Finding your way in memory](#finding-your-way-in-memory)
- [Driving the game from a script](#driving-the-game-from-a-script)
- [Runs that repeat exactly](#runs-that-repeat-exactly)
- [Trying the whole game](#trying-the-whole-game)
- [Speed, menus and options](#speed-menus-and-options)
- [Long waits that are not slowness](#long-waits-that-are-not-slowness)
- [Touch for a game made for buttons](#touch-for-a-game-made-for-buttons)

## Finding your way in memory

- **Who calls this function?** Register a host function at its address, read the return addresses on the guest stack, repeat the one or two instructions it covers, and continue after them. It works in the middle of a function too. Log only the calls that matter: logging every call of the random generator slowed the game until the script timed out.
- **Then look for readable names near the callers.** The dispatcher of the game's scripts had commands such as `bomb_start` and `bomb_select_random_component`, which gave the exact place to hook.
- **Count the objects of a C++ class in a memory dump**, when the game was built with RTTI: the text of the class name leads to its typeinfo, that to the table of virtual functions, and live objects begin with the address of that table. It says which minigames a level contains without looking at pictures.
- **A field that fits on one level may fit by chance.** "The number of gears" was 10 on the board in use, and 7, 2 and 6 on others with 17, 10 and 29 gears: the end of the list could not be touched. Walk the list until its entries stop making sense, on at least four levels, and compare.
- **Names taken by position are guesses.** The list of names beside the code was in the right order and still wrong. Where the game finds things by hash, accept a name only when its hash is really in the data.
- **What is on screen now?** Read which objects exist in the game's own table. For movies, hook the system call that decodes a picture and count 0.5 s after the last one: it needs no change in the host and works on every platform.

## Driving the game from a script

- **Commands from a text file** that the running program keeps reading: `run N`, `press <buttons> N N`, `shot FILE`, `peek`, `poke`, `save-ram`, `where`, `say MARK`. Keep **one** instance open and append to the file: about 50 seconds of navigation are then paid once. Three instances at once took 98 to 250 s and hit the timeouts.
- **Read the state before acting.** Take from memory which menu is open and which piece is selected. Fixed waits and counted turns went to the wrong screen as soon as a movie took longer or the machine was busy.
- Skip the drawing until the scene of interest (`draw 0`): 1.5 to 2 times faster with software graphics.
- **A player that wanders at random proves only what it finishes.** Two levels looked blocked for hours. An open instance, a few moves and a picture after each showed the rule in ten minutes.
- **Record where the player is with each picture.** A scene saved as the ending of level 4 belonged to level 5. One run is not a limit either: a mode "finished" after 15 puzzles in one run had 20 in the next.
- Try a new measuring script on one instance first. Eight runs were lost to a missing Python module.

## Runs that repeat exactly

A fixed clock is not enough. **Four things must stop depending on the computer:**

1. the clock: count the work of the interpreter instead (20 us for each unit here), and also the turns of the scheduler, or threads that only switch never move time;
2. the length of a time slice;
3. the graphics thread: wait for it after each display list;
4. the date.

It took about 70 lines: `patches/0010-simulated-clock.patch`. **Proof:** two processes at once with the same commands, comparing the whole memory at several points. They were equal to the last byte at the first attempt.

It also allows two renderers to be compared on the same frame. A lamp that looked wrong in one of them was only blinking.

**Random levels.** A seed fixed at start is not enough when menu effects draw from the same generator at every frame: the result depends on how long the menus stayed open. Give the game's logic its own generator, chosen by the address of the caller, and restart it when a level begins. The same level then appears in the browser and on Windows.

## Trying the whole game

- **Decode the save first.** A save with everything unlocked, signed again, opened all 35 levels in about half an hour. The game accepting it proves that the format is understood. Check both ways: real saves must match, and a wrong checksum must be refused. Look for the hash function beside the code that reads the values.
- **Cheats call the game's own function.** Find what every puzzle calls when it is solved, and call that: score, animation and progress stay right. Use it only on the piece on screen. Calling it on objects not opened yet crashed the game, and the fault was the cheat's.
- Say how each part was tried: "played" and "opened with a cheat" are different. See [`COMPATIBILITY.md`](project-layout.md#compatibilitymd).

## Speed, menus and options

- **60 FPS may be one number.** Follow the callers of the game's clock function up to the main loop. Here the step was `3000 / rate`, with the rate in a global variable. Check that the game's own clock still runs at the right speed.
- **An automatic 30/60 mode counts the pictures really shown**, not only the time spent: 45 uneven pictures a second passed every check on time and looked worse than 30. A frame that used its whole budget counts as late.
- **New options go in the game's own menu.** Find the list of the open menu in memory and copy an entry: font, colours, movement and sounds come free. Copy the state of the fade as a whole group, or the copies stay invisible. A free place in the game's table of texts avoids "STRING NOT FOUND". Entries change value in place; the owner refused a separate settings page.
- **"Skip intro" by offering no movie decoder**: the game goes past its movie files by itself, with no simulated button.
- **Player names.** Answer the console's keyboard request with the phone's own dialog, a window in the page, and a small keyboard drawn by the program on the desktop, where a gamepad cannot type. After it closes, ignore the finger until it is lifted.
- **Changing a default that is already in players' files.** They said `frame_rate=auto` although nobody had chosen it. Read the old word as the new default, and write a different one (`automatic`) for a real choice.

## Long waits that are not slowness

- **Separate waiting from computing.** Log for each frame its time and whether it is black. 245 black vblanks at a steady 30 pictures a second, with little work, mean that the game is waiting. Here it loaded a dozen files with a state machine that took one step per picture. Repeating the step until the state stops changing: 245 to 69 vblanks, on any computer.
- To find such a place, log the file calls with the frame number and the return addresses. Equal distances mean one step per picture.
- **Fast-forward** (*hell2k*): measure drawing first. Software graphics took about 27 of 30 ms, so running frames without waiting gained nothing, and not drawing 14 frames of 16 did.
  - Keep executing the display lists and moving the vertex and index addresses, or later primitives read wrong data.
  - Do not count frames that wait for the disc.
  - Do not leave out of the count the frames that exceed the time budget: on a slow device the skip would never end.

## Touch for a game made for buttons

**Let the buttons do the work.** Read the game's memory to understand the finger, then press the game's own buttons: rules, sound and animation stay right. Code: `src/game/direct_touch.cpp`, `board_touch.cpp`, `menu_touch.cpp`.

**Pieces**
- Do not keep a table of places on the picture: boards grow and cameras move. At each touch read camera and pieces, project them, take the nearest.
- To choose a piece in one step, replace the game's answer to "which piece lies in this direction?" with the touched one, for one press.
- On a grid, search the shortest way to the touched cell (breadth-first) and work it out again at every step, with the nearest reachable cell for walls. A piece that turns before moving keeps its old direction in memory until the turn ends: count the turn in progress, or it turns for ever. Give up after 12 presses that move nothing.
- Something heavy overshoots the finger. Count its stopping distance in advance (speed squared times a constant).
- When the game changes camera during an action, measure the finger from where it came down.

**Pressing**
- **Press until heard.** After a direction the game ignored every button for about 18 vblanks. Counting them failed. Pressing until memory shows the effect, for at most 45 vblanks, worked everywhere.
- The sign to wait for must be in the **rules' data, not in the picture**. An animation was never seen at 60 pictures a second, so one tap switched a junction six times; the test at 30 had passed.

**Menus**
- Read entries, position, grey flag and the entries above, below, left and right of each. Find the shortest way, press it, and confirm when the finger lifts. Allow only the steps needed plus two, or a grey entry gets presses for ever.
- Try every menu. Faults found only that way: taps lost while a menu fades in; YES and NO linked only by left and right; entries anchored to an edge of the screen; screens without choices, where BACK must still work.

**Buttons on screen**
- Show only those the current part of the game needs, from a file that can be edited part by part. Hide them while real buttons are used, or after a few taps where the picture itself can be touched, and leave a small sign that brings them back.
- Before showing the buttons of a menu, wait until it has lasted 30 vblanks: between two movies a menu exists for about 5.

**Checking**
- The rules that show and hide buttons in a web page can be tested by giving it the names of the places, without playing to each one.
- Compare what the finger can select with what the direction buttons can reach, on several levels: the difference must be zero.
- Try the first thing a new player would do. The crank of one puzzle was selected but not yet taken when the level opened. Every scripted test had tapped it first, because its author knew.
- Touch events simulated in the desktop program took one minute where the Android emulator took fifteen.
