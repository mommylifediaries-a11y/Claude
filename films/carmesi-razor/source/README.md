# Source video

- `carmesi-reference-1080p.mp4`: a 1080p copy of the reference reel, kept in the repo.
- The 4K original (259 MB, too big for the repo) is on Google Drive. To get it back:

```sh
curl -L -o source/carmesi-original-4k.mp4 "https://drive.usercontent.google.com/download?id=1Pk701qBRa6CTcvtq73Y889zENds8-PD4&export=download&confirm=t"
```

Every frame: `ffmpeg -i source/carmesi-original-4k.mp4 -vf scale=540:-1 frames/f%04d.jpg` (1,441 frames, git-ignored).
