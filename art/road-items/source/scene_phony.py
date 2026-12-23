"""Big Phony on his tower square, for the pictures of his throw. Run by the scene files after scene_common.py."""
for m_ in ('kit', 'anim', 'tiers', 'stage', 'sheet', 'moves', 'build'): sys.modules.pop(m_, None)      # other folders have files of the same name
sys.path.insert(0, HERE)
import phony                                                            # noqa: E402  puts his own source folder first
import stage as tower_stage                                             # noqa: E402  the one of decoy-tower
keep_ = sys.argv; sys.argv = ['blender', '--']; him = tower_stage.model(); sys.argv = keep_


def square(i): m = D.objects['TowerSquare_%02d' % i].matrix_world; return m.translation.copy(), m.to_euler().z


def tower_at(c, yaw, a, s, clip_, t, bag_=None):
    """Him at one moment of a clip. bag_: name of the bag that is still in his hands."""
    p, show, hide = phony.pose(him, clip_, t, 0, s >= 3); T = tower_stage.tower(him, a, s, c - Z * .02, yaw, p, show, hide); bpy.context.view_layer.update()
    if bag_ and phony.bag_at(him, clip_, t, bag_): place(still(NB, bag_ + '_Mesh', bag_ + '_Held', 1), T[phony.on(clip_)].matrix_world @ phony.bag_at(him, clip_, t, bag_))
    return T
