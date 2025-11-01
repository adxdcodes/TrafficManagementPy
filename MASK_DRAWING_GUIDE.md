# 🎭 Mask Drawing Feature - User Guide

## Overview

The mask drawing feature allows you to define **regions of interest** in your videos. Only the masked area will be processed for object detection, which:
- **Improves performance** by ignoring irrelevant areas
- **Reduces false positives** from background objects
- **Focuses processing** on critical zones (e.g., specific lanes, intersections)

## ✅ How to Use

### Step 1: Upload a Video File
1. Click the **"📁 Video Upload"** tab
2. Click **"Select Video File"** and choose a video
3. Wait for the video preview to appear

### Step 2: Draw the Mask
1. Click the **"Draw Mask"** button
2. Click on the video preview to add points
3. Each click adds a point to create a polygon
4. The polygon will appear in **semi-transparent red**
5. Click near the **first point** (marked with "1") to close the polygon
6. The polygon will automatically close

### Step 3: Finish or Adjust
- **To finish**: The mask auto-closes when you click near the first point
- **To reposition**: Click and drag the entire mask after it's closed
- **To clear**: Click the **"Clear Mask"** button and start over

### Step 4: Process Video
1. Click **"Upload & Process"** button
2. The video will be processed with only the masked region analyzed
3. Objects outside the mask will be ignored

## 🎯 Mask Drawing Tips

### Creating a Good Mask

#### ✅ DO:
- **Start at a corner** of your region of interest
- **Click carefully** to place precise points
- **Use 4-6 points** for simple rectangular areas
- **Use more points** (8-12) for complex shapes
- **Cover the full area** you want to monitor

#### ❌ DON'T:
- Click too fast (wait for the point to appear)
- Make the polygon too small
- Include unnecessary background areas
- Create self-intersecting polygons

### Example Scenarios

#### Scenario 1: Single Lane Monitoring
```
Video: Highway with 3 lanes
Goal: Monitor only the right lane

Steps:
1. Upload highway video
2. Click "Draw Mask"
3. Click 4 corners around the right lane:
   - Top-left of lane
   - Top-right of lane
   - Bottom-right of lane
   - Bottom-left of lane
4. Click near first point to close
```

#### Scenario 2: Intersection Monitoring
```
Video: Traffic intersection
Goal: Monitor only the crossing area

Steps:
1. Upload intersection video
2. Click "Draw Mask"
3. Click 8-10 points around the intersection zone
4. Create an octagon or irregular shape
5. Close the polygon
```

#### Scenario 3: Multiple Regions (Use Multiple Channels)
```
Video: Parking lot
Goal: Monitor 3 parking zones

Solution:
- Channel 1: Mask for zone A
- Channel 2: Mask for zone B
- Channel 3: Mask for zone C
(Upload same video to each channel with different masks)
```

## 🎨 Visual Indicators

### Colors & Symbols
| Element | Appearance | Meaning |
|---------|------------|---------|
| **Polygon Fill** | Semi-transparent red | Masked area (will be processed) |
| **Polygon Border** | Solid red line | Mask boundary |
| **Points** | Green circles with white border | Clickable mask points |
| **First Point** | Green circle with "1" | Starting point (click near to close) |

### Cursor States
| Cursor | State | Action |
|--------|-------|--------|
| **Crosshair** | Drawing mode | Click to add points |
| **Move (hand)** | Dragging mode | Drag to reposition mask |
| **Default** | View mode | Mask is set, not editing |

## 🔧 Advanced Features

### Repositioning the Mask
Once your mask is drawn:
1. Click **inside** the masked polygon
2. **Hold and drag** to move the entire mask
3. **Release** to drop it in the new position
4. The mask stays within video boundaries

### Editing the Mask
To edit an existing mask:
1. Click **"Clear Mask"** button
2. Click **"Draw Mask"** again
3. Draw a new mask from scratch

### Saving Mask for Reuse
Currently, masks are **per-upload** and not saved. For repeated use:
- **Workaround**: Take a screenshot of your mask coordinates from the console
- **Future feature**: Save/load mask presets (coming soon!)

## 📊 Mask in Action

### What Happens When You Process?

#### Without Mask:
```
[Entire video frame is processed]
- All objects detected
- Higher processing time
- More false positives possible
```

#### With Mask:
```
[Only masked region processed]
- Only objects in mask detected
- Faster processing
- Reduced false positives
- Focused results
```

### JSON Output
The mask is sent to the server as:
```json
{
  "mask": [
    {"x": 0.2, "y": 0.3},
    {"x": 0.8, "y": 0.3},
    {"x": 0.8, "y": 0.7},
    {"x": 0.2, "y": 0.7}
  ]
}
```
Coordinates are normalized (0-1 range relative to video dimensions).

## 🐛 Troubleshooting

### Problem: Can't see the canvas to draw
**Solution**: Make sure you've selected a video file first. The canvas only appears when a video is loaded.

### Problem: Points not appearing when clicking
**Solution**: 
- Click **"Draw Mask"** button first
- Make sure you're clicking on the **video preview**, not elsewhere
- Try clicking slower - wait for each point to appear

### Problem: Can't close the polygon
**Solution**: 
- You need **at least 3 points**
- Click **within 15 pixels** of the first point (marked with "1")
- The polygon will auto-close when you click close enough

### Problem: Mask moved by accident
**Solution**:
- Click **"Clear Mask"** to remove it
- Click **"Draw Mask"** to start fresh
- Be careful not to click inside the polygon unless you want to move it

### Problem: Mask not applying to video processing
**Solution**:
- Make sure you drew the mask **before** clicking "Upload & Process"
- Check the status message - it should say "Mask set with X points"
- Verify the mask is visible on the video preview

### Problem: Video preview is too small to draw precisely
**Solution**:
- The video preview auto-sizes to fit
- On smaller screens, zoom your browser (Ctrl/Cmd + "+")
- Use browser dev tools to force a larger preview size

## 💡 Pro Tips

### Tip 1: Use Video Frame for Reference
1. Load your video
2. **Pause** at a representative frame
3. Draw your mask based on that frame
4. The mask will apply to all frames

### Tip 2: Start Simple
- Begin with a simple **4-point rectangle**
- Test the processing
- Refine with more complex shapes if needed

### Tip 3: Test with Short Videos First
- Upload a **5-10 second clip** first
- Verify your mask covers the right area
- Then process longer videos

### Tip 4: Multiple Angles
For videos with camera movement:
- Draw a **larger mask** that covers the area even when camera moves
- OR: Use multiple channels with different masks for different video segments

### Tip 5: Save Time with Templates
Common shapes you might reuse:
- **Full frame**: Don't use a mask at all
- **Center rectangle**: For forward-facing dashcam videos
- **Bottom half**: For overhead cameras monitoring ground traffic
- **Left/Right lanes**: For lane-specific monitoring

## 🎬 Quick Start Example

### Complete Workflow
```
1. Open http://127.0.0.1:8000/
2. Select Channel 1
3. Click "📁 Video Upload" tab
4. Select "vids/1.mp4"
5. Wait for video preview to load
6. Click "Draw Mask"
7. Click 4 corners around the area of interest
8. Click near first point to close
9. See status: "✓ Mask set with 4 points"
10. Click "Upload & Process"
11. Watch processing with mask applied!
```

## 📝 Keyboard Shortcuts (Future Feature)

Coming soon:
- `Esc` - Cancel mask drawing
- `Delete` - Clear current mask
- `Ctrl+Z` - Undo last point
- `Enter` - Finish/close mask

## 🔮 Future Enhancements

Planned features:
- [ ] Save mask presets by name
- [ ] Load saved masks
- [ ] Undo/redo points
- [ ] Snap to grid
- [ ] Shape tools (rectangle, circle, ellipse)
- [ ] Mask opacity slider
- [ ] Multiple masks per video
- [ ] Exclude mode (process everything EXCEPT masked area)
- [ ] Smart edge detection (auto-snap to video features)

---

**Version**: 1.0  
**Last Updated**: November 1, 2025  
**Feature Status**: ✅ Fully Functional
