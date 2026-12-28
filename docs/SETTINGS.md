# Settings index

This index records the settings registered in the pinned Classic source. The
launcher reads the same engine definitions. Availability depends on the selected
engine, hardware and game version. A listed setting has a source definition.
Its effect in a running game has not been verified here.

The game-block entries use the engine's own apply rules. The other entries
record the declared live or restart behavior. Input-action bindings are
summarized under Controls because their behavior depends on the game.

Sources [game block registry](https://github.com/DKSus17/Suspect/blob/eb76851d91bfe86e76d40ff6b5d48f49f12894e4/engine/crates/suspect-settings-core/src/registry.rs)
and [LarpingBeer settings](https://github.com/DKSus17/Suspect/blob/eb76851d91bfe86e76d40ff6b5d48f49f12894e4/engine/crates/suspect-settings-core/src/own.rs).

| Key | Display name | Group | Apply |
| --- | --- | --- | --- |
| `ambient_lighting_quality` | Ambient lighting quality | Game block | Engine-defined |
| `desired_fps` | Desired frame rate | Game block | Engine-defined |
| `global_illumination_quality` | Global illumination quality | Game block | Engine-defined |
| `graphics_quality_preset` | Graphics quality preset | Game block | Engine-defined |
| `lighting_quality` | Lighting quality | Game block | Engine-defined |
| `mirror_quality` | Mirror quality | Game block | Engine-defined |
| `particle_quality` | Particle quality | Game block | Engine-defined |
| `subsurface_scatter_quality` | Subsurface scattering | Game block | Engine-defined |
| `tessellation` | Tessellation | Game block | Engine-defined |
| `texture_quality` | Texture quality | Game block | Engine-defined |
| `async_compute_enabled` | Asynchronous compute | Game block | Engine-defined |
| `alpha_transmission` | Light through thin surfaces | Game block | Engine-defined |
| `bvh_quality` | Ray-tracing structure quality | Game block | Engine-defined |
| `decal_quality` | Decal quality | Game block | Engine-defined |
| `decoration_resolution_shift` | Decoration texture shift | Game block | Engine-defined |
| `deepsurface_quality` | Deep surface quality | Game block | Engine-defined |
| `directional_screen_space_shadow_quality` | Sun screen-space shadows | Game block | Engine-defined |
| `fur_display_quality` | Fur display quality | Game block | Engine-defined |
| `grass_lod` | Grass detail distance | Game block | Engine-defined |
| `hair_gpu_memory_budget` | Hair memory budget | Game block | Engine-defined |
| `hair_simulation_quality` | Hair simulation quality | Game block | Engine-defined |
| `tex_lod_scale_global` | Texture distance, all | Game block | Engine-defined |
| `tex_lod_scale_mat_high` | Texture distance, high mat. | Game block | Engine-defined |
| `tex_lod_scale_mat_med` | Texture distance, medium mat. | Game block | Engine-defined |
| `tex_lod_scale_mat_low` | Texture distance, low mat. | Game block | Engine-defined |
| `tex_lod_scale_buildings` | Texture distance, buildings | Game block | Engine-defined |
| `tex_lod_scale_objects` | Texture distance, objects | Game block | Engine-defined |
| `tex_lod_scale_hd` | Texture distance, HD models | Game block | Engine-defined |
| `tex_lod_scale_orphan_hd` | Texture distance, lone HD | Game block | Engine-defined |
| `tex_lod_scale_lod` | Texture distance, distant | Game block | Engine-defined |
| `tex_lod_scale_slod1` | Texture distance, far 1 | Game block | Engine-defined |
| `tex_lod_scale_slod2` | Texture distance, far 2 | Game block | Engine-defined |
| `tex_lod_scale_slod3` | Texture distance, far 3 | Game block | Engine-defined |
| `tex_lod_scale_slod4` | Texture distance, far 4 | Game block | Engine-defined |
| `small_cull_threshold` | Small object cull size | Game block | Engine-defined |
| `max_tex_upgrades_per_frame` | Texture upgrades a frame | Game block | Engine-defined |
| `texture_streaming_quality` | Texture streaming quality | Game block | Engine-defined |
| `lens_flares_screen_res_div_exponent` | Lens flare resolution shift | Game block | Engine-defined |
| `particle_lighting_quality` | Particle lighting quality | Game block | Engine-defined |
| `ped_max_texture_quality` | People texture limit | Game block | Engine-defined |
| `ped_prop_max_texture_quality` | People props texture limit | Game block | Engine-defined |
| `pom_quality` | Parallax occlusion quality | Game block | Engine-defined |
| `rt_directional_shadows` | Ray-traced sun shadows | Game block | Engine-defined |
| `rt_local_shadows` | Ray-traced local shadows | Game block | Engine-defined |
| `rt_lod_light_shadows` | Ray-traced distant lights | Game block | Engine-defined |
| `rt_dynamic_shadows` | Ray-traced moving shadows | Game block | Engine-defined |
| `shadow_alpha_shadow_quality` | See-through shadow quality | Game block | Engine-defined |
| `shadow_alpha_tinted_shadows` | Tinted see-through shadows | Game block | Engine-defined |
| `shadow_grass_shadows` | Grass shadows | Game block | Engine-defined |
| `shadow_long_shadows` | Long shadows | Game block | Engine-defined |
| `shadow_particle_shadows` | Particle shadows | Game block | Engine-defined |
| `sharpen_intensity` | Sharpening strength (adv.) | Game block | Engine-defined |
| `ssro_sample_count` | Screen-space samples | Game block | Engine-defined |
| `transfer_queues_enabled` | Transfer queues | Game block | Engine-defined |
| `tree_quality` | Tree quality | Game block | Engine-defined |
| `imposter_quality` | Imposter quality | Game block | Engine-defined |
| `vehicle_lod_bias` | Vehicle detail bias | Game block | Engine-defined |
| `vehicle_max_texture_quality` | Vehicle texture limit | Game block | Engine-defined |
| `vehicle_hd_count` | High-detail vehicles | Game block | Engine-defined |
| `volumetrics_lighting_quality` | Volumetric lighting quality | Game block | Engine-defined |
| `volumetrics_raymarch_quality` | Volumetric ray-march quality | Game block | Engine-defined |
| `volumetrics_raymarch_resolution_unclamped` | Volumetric full resolution | Game block | Engine-defined |
| `water_lighting_quality` | Water lighting quality | Game block | Engine-defined |
| `water_reflection_res_x` | Water reflection width | Game block | Engine-defined |
| `water_reflection_res_y` | Water reflection height | Game block | Engine-defined |
| `water_reflection_ssr` | Water screen-space reflection | Game block | Engine-defined |
| `water_simulation_quality` | Water simulation quality | Game block | Engine-defined |
| `water_surface_wave_sim_quality` | Water wave simulation | Game block | Engine-defined |
| `water_tessellation_quality` | Water tessellation | Game block | Engine-defined |
| `world_height_shadow_quality` | Height-map shadow quality | Game block | Engine-defined |
| `map_msaa` | Map multisampling | Game block | Engine-defined |
| `vrs_enabled` | Variable-rate shading | Game block | Engine-defined |
| `timecycle_quality` | Time-of-day quality | Game block | Engine-defined |
| `manual_mip_bias` | Texture level bias | Game block | Engine-defined |
| `monitor` | Performance monitor | Monitor | Live |
| `monitor_corner` | Monitor position | Monitor | Live |
| `monitor_opacity` | Monitor background | Monitor | Live |
| `monitor_scale` | Monitor size | Monitor | Live |
| `monitor_gpu` | Show the GPU | Monitor | Live |
| `monitor_cpu` | Show the CPU | Monitor | Live |
| `monitor_memory` | Show the memory | Monitor | Live |
| `monitor_sensors` | Show the sensors | Monitor | Live |
| `monitor_graph` | Show the frame graph | Monitor | Live |
| `monitor_modes` | Show the active options | Monitor | Live |
| `monitor_key` | Monitor key | Monitor | Live |
| `menu_key` | Menu key | Monitor | Live |
| `compare_key` | Compare key | Monitor | Live |
| `crowd_density` | Crowd density | Game | Live |
| `traffic_density` | Traffic density | Game | Live |
| `discord_presence` | Discord Rich Presence | Game | Live |
| `audio_output` | Sound output | Game | Restart |
| `fps_mode` | FPS mode | Performance | Restart |
| `draw_scale` | Draw distance scale | Performance | Live |
| `ray_tracing` | Ray tracing preset | RayTracing | Restart |
| `host_ray_tracing` | Ray tracing on the card | RayTracing | Restart |
| `picture_mode` | Picture mode | Picture | Restart |
| `ultrawide` | Ultrawide | Picture | Restart |
| `anisotropy` | Anisotropic filtering | Picture | Restart |
| `dark_edges` | Dark screen edges | Picture | Live |
| `hdr_with_windows` | HDR when Windows has it on | Picture | Restart |
| `game_hdr_peak` | Game HDR peak brightness | Picture | Live |
| `game_hdr_black_level` | Game HDR black level | Picture | Live |
| `game_hdr_brightness` | Game HDR brightness | Picture | Live |
| `frame_warp_reach` | Frame Warp reach | Picture | Live |
| `neural_rendering_scale` | Neural Rendering resolution | Picture | Live |
| `neural_rendering_route` | Neural Rendering model | Picture | Restart |
| `neural_rendering_place` | Where Neural Rendering works | Picture | Restart |
| `neural_rendering_style` | Neural Rendering style | Picture | Live |
| `kept_textures_mb` | Kept fine textures (MB) | Memory | Restart |
| `inflate_cache_mb` | Decompressed data cache (MB) | Memory | Restart |
| `texture_thinning` | Automatic texture reduction | Memory | Live |
| `vram_zones` | VRAM management by zones | Memory | Live |
| `ds_effects` | DualSense effects | Controller | Restart |
| `ds_lightbar_color` | DualSense light bar colour | Controller | Live |
| `ds_strength_left` | Left trigger strength | Controller | Live |
| `ds_strength_right` | Right trigger strength | Controller | Live |
| `left_stick_sensitivity` | Left stick sensitivity | Controller | Live |
| `left_stick_curve` | Left stick curve | Controller | Live |
| `right_stick_sensitivity` | Right stick sensitivity | Controller | Live |
| `right_stick_curve` | Right stick curve | Controller | Live |
| `pad_a` | Gamepad A | Controller | Live |
| `pad_b` | Gamepad B | Controller | Live |
| `pad_x` | Gamepad X | Controller | Live |
| `pad_y` | Gamepad Y | Controller | Live |
| `pad_lb` | Gamepad LB | Controller | Live |
| `pad_rb` | Gamepad RB | Controller | Live |
| `pad_ls` | Gamepad left stick click | Controller | Live |
| `pad_rs` | Gamepad right stick click | Controller | Live |
| `pad_view` | Gamepad View | Controller | Live |
| `pad_menu` | Gamepad Menu | Controller | Live |
| `pad_up` | Gamepad d-pad up | Controller | Live |
| `pad_down` | Gamepad d-pad down | Controller | Live |
| `pad_left` | Gamepad d-pad left | Controller | Live |
| `pad_right` | Gamepad d-pad right | Controller | Live |
