"""Joins work/film/*.png into renders/whale-drop.mp4 at 30 fps. blender -b -P film.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
reset(); s = bpy.context.scene; F_ = sorted(f for f in os.listdir(WORK + '/film') if f[:3].isdigit()); miss = sorted(set(range(int(F_[0][:3]), int(F_[-1][:3]) + 1)) - {int(f[:3]) for f in F_}); assert not miss, miss
e = s.sequence_editor_create(); q = e.strips.new_image('f', WORK + '/film/' + F_[0], 1, 1)
for f in F_[1:]: q.elements.append(f)
q.frame_final_duration = len(F_); s.frame_start, s.frame_end = 1, len(F_); s.render.fps = 30; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 960, 600, 100; s.view_settings.view_transform = 'Standard'
r = s.render; r.image_settings.media_type = 'VIDEO'; r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'; r.ffmpeg.constant_rate_factor = 'HIGH'; r.ffmpeg.gopsize = 15; r.use_file_extension = True
os.makedirs(ROOT + '/renders', exist_ok=True); r.filepath = ROOT + '/renders/whale-drop.mp4'; bpy.ops.render.render(animation=True); print('FILM', len(F_), 'frames', os.listdir(ROOT + '/renders'))
