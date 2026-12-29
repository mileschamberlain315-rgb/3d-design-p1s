"""Antigravity 3D Ring Creator Package."""

# Compatibility shim for manifold3d >= 4.0.0 where `circular_segments=` was renamed to `quality=`.
# Keeps all 71 ring-generator callsites working seamlessly on both manifold3d 3.x and 4.x!
try:
    import manifold3d as _m3d

    def _needs_quality_shim() -> bool:
        try:
            _m3d.Manifold.cylinder(1.0, 1.0, circular_segments=8)
            return False
        except TypeError:
            return True

    if _needs_quality_shim():
        def _wrap_circ(orig_fn):
            def _wrapped(*args, **kwargs):
                if "circular_segments" in kwargs:
                    kwargs.setdefault("quality", kwargs.pop("circular_segments"))
                return orig_fn(*args, **kwargs)
            return staticmethod(_wrapped)

        for _cls, _name in (
            (_m3d.Manifold, "cylinder"),
            (_m3d.Manifold, "sphere"),
            (_m3d.Manifold, "revolve"),
            (_m3d.CrossSection, "circle"),
        ):
            if hasattr(_cls, _name):
                setattr(_cls, _name, _wrap_circ(getattr(_cls, _name)))
except Exception:
    pass
