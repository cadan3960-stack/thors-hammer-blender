# Preview host

`Assets/DeadMansDraw/Scripts` is the game. These projects compile those same files, unmodified, without the Unity Editor:

- `Shim/`     a small stand-in for the parts of `UnityEngine` the game uses (not part of the Unity project)
- `Game/`     compiles the Unity scripts against the shim
- `Headless/` runs the game with no graphics and plays it automatically (`dotnet run -c Release --project Headless`)
- `Web/`      runs the game in a browser through WebGL 2 (`./build_web.sh`)

It exists for automated playtests and quick previews. The shipping target is the Unity project itself.
