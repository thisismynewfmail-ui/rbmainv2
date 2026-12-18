/* The thumbnail studio's wardrobe: whole outfits of real catalogue items,
   put together per world and per side, so every player on every picture is
   dressed like somebody who chose it -- one colour story each, their own
   silhouette, the team they are on readable at a glance from what they
   chose to wear (the game puts no team marker on an avatar; players dress
   for their side).  Every player has the company's skin, #ffdd45. */
(function (global) {
  'use strict';

  function L(body, items, extra) {
    var o = { body: body, items: items };
    if (extra) Object.keys(extra).forEach(function (k) { o[k] = extra[k]; });
    return o;
  }

  var LOOKS = {
    // ------------------------------------------------ Blackout Relay: CTF
    relay_red: [
      L('male', { shirt: 'shirt_ny24_pyro_vest', pants: 'pants_ny24_blast_trousers', hat: 'hat_jl25_pyro_hard_hat', face: 'face_ny24_kaboom', belt: 'belt_utility' }),
      L('female', { shirt: 'shirt_tee_red', pants: 'pants_cargo', hat: 'hat_bandana', hair: 'hair_ponytail', face: 'face_grin', back: 'back_cape' }),
      L('male', { shirt: 'shirt_ea24_hatchery_flannel', pants: 'pants_jeans', hat: 'hat_hw25_cannonball_helmet', face: 'face_angry', belt: 'belt_leather' }),
      L('female', { shirt: 'shirt_xm26_expedition_parka', pants: 'pants_jl25_pyro_cargo', hat: 'hat_ny24_blast_goggles', hair: 'hair_hw26_ember_quiff', face: 'face_jl25_ka_boom' }),
      L('male', { shirt: 'shirt_hw25_ringmaster_coat', pants: 'pants_tux', hair: 'hair_jl23_pompadour', face: 'face_cool', belt: 'belt_hw25_strongman_belt' }),
      L('female', { shirt: 'shirt_hw26_harvest_flannel', pants: 'pants_camo', hat: 'hat_jl26_liberty_cap', hair: 'hair_long', face: 'face_jl22_face_paint', back: 'back_jetpack' }),
      L('male', { shirt: 'shirt_tee_red', pants: 'pants_ny24_blast_trousers', hat: 'hat_ny24_firecracker_fez', hair: 'hair_crop', face: 'face_stoic', belt: 'belt_sash' }),
      L('female', { shirt: 'shirt_ny24_pyro_vest', pants: 'pants_cargo', hair: 'hair_jl25_lit_fuse_mohawk', face: 'face_ny25_laser_eyes', back: 'back_ny24_rocket_rack' })
    ],
    relay_blue: [
      L('male', { shirt: 'shirt_jl25_garrison_coatee', pants: 'pants_jeans', hat: 'hat_jl25_garrison_shako', face: 'face_stoic', belt: 'belt_xm24_watch_belt' }),
      L('female', { shirt: 'shirt_hoodie_blue', pants: 'pants_jeans', hat: 'hat_beanie', hair: 'hair_bob', face: 'face_grin', back: 'back_backpack' }),
      L('male', { shirt: 'shirt_xm24_conductor_coat', pants: 'pants_xm24_hickory_overalls', hat: 'hat_xm24_drivers_cap', face: 'face_cool' }),
      L('female', { shirt: 'shirt_xm22_fair_isle', pants: 'pants_xm22_snow_pants', hat: 'hat_snow_cap', hair: 'hair_waves', face: 'face_xm26_frostbitten' }),
      L('male', { shirt: 'shirt_ea26_order_of_the_egg', pants: 'pants_jl24_star_field', hair: 'hair_spikes', face: 'face_sp24_woad_warrior', belt: 'belt_utility' }),
      L('female', { shirt: 'shirt_hawaiian', pants: 'pants_jl23_jorts', hat: 'hat_visor', hair: 'hair_swept', face: 'face_cool' }),
      L('male', { shirt: 'shirt_jl26_continental_coat', pants: 'pants_ny22_starlit_slacks', hat: 'hat_xm26_trapper', face: 'face_angry', back: 'back_jl22_flag_cape' }),
      L('female', { shirt: 'shirt_ny26_silver_sequin', pants: 'pants_ny22_starlit_slacks', hair: 'hair_ny26_silver_pixie', face: 'face_ny26_crystal_gaze', back: 'back_ny26_streamer_cape' })
    ],
    // ------------------------------------------------ Last Light: survivors
    survivors: [
      L('male', { shirt: 'shirt_soldier', pants: 'pants_camo', hat: 'hat_bucket', face: 'face_angry', belt: 'belt_utility', back: 'back_backpack' }),
      L('female', { shirt: 'shirt_hivis', pants: 'pants_cargo', hat: 'hat_hard_hat', hair: 'hair_ponytail', face: 'face_shock', belt: 'belt_jl25_fuse_bandolier' }),
      L('male', { shirt: 'shirt_hw26_harvest_flannel', pants: 'pants_jeans', hat: 'hat_cowboy', face: 'face_stoic', belt: 'belt_leather' }),
      L('female', { shirt: 'shirt_xm26_expedition_parka', pants: 'pants_ny24_blast_trousers', hat: 'hat_ny24_blast_goggles', hair: 'hair_long', face: 'face_ny24_soot' }),
      L('male', { shirt: 'shirt_ny24_pyro_vest', pants: 'pants_jl25_pyro_cargo', hat: 'hat_jl25_blast_goggles', hair: 'hair_ny24_burnt_frizz', face: 'face_jl25_ka_boom', back: 'back_jl24_lantern_yoke' }),
      L('female', { shirt: 'shirt_hoodie_blue', pants: 'pants_hw22_dug_up', hair: 'hair_bunches', face: 'face_angry', back: 'back_hw22_night_watch' }),
      L('male', { shirt: 'shirt_ea24_hatchery_flannel', pants: 'pants_cargo', hat: 'hat_hw22_night_cap', hair: 'hair_crop', face: 'face_cool', belt: 'belt_utility' }),
      L('female', { shirt: 'shirt_soldier', pants: 'pants_jeans', hat: 'hat_jl24_lamplighter_cap', hair: 'hair_buns', face: 'face_stoic', back: 'back_backpack' })
    ],
    // ------------------------------------------------ Rail Rivals
    rail_red: [
      L('male', { shirt: 'shirt_hw25_ringmaster_coat', pants: 'pants_xm24_hickory_overalls', hat: 'hat_xm24_smokestack_topper', face: 'face_xm24_sooty_grin', belt: 'belt_leather' }),
      L('female', { shirt: 'shirt_ea24_hatchery_flannel', pants: 'pants_xm24_hickory_overalls', hat: 'hat_hw22_night_cap', hair: 'hair_xm25_alpine_braids', face: 'face_ny24_soot' }),
      L('male', { shirt: 'shirt_tee_red', pants: 'pants_jeans', hat: 'hat_cowboy', face: 'face_angry', belt: 'belt_leather' }),
      L('female', { shirt: 'shirt_hw26_harvest_flannel', pants: 'pants_cargo', hat: 'hat_bandana', hair: 'hair_long', face: 'face_grin', belt: 'belt_utility' }),
      L('male', { shirt: 'shirt_ny24_pyro_vest', pants: 'pants_jl25_pyro_cargo', hat: 'hat_jl25_pyro_hard_hat', face: 'face_jl25_ka_boom', back: 'back_backpack' }),
      L('female', { shirt: 'shirt_xm26_expedition_parka', pants: 'pants_xm24_hickory_overalls', hat: 'hat_xm24_reindeer_plume', hair: 'hair_sp22_ginger_tufts', face: 'face_cool' })
    ],
    rail_blue: [
      L('male', { shirt: 'shirt_xm24_conductor_coat', pants: 'pants_tux', hat: 'hat_xm24_conductor_cap', face: 'face_stoic', belt: 'belt_xm24_watch_belt' }),
      L('female', { shirt: 'shirt_hoodie_blue', pants: 'pants_xm24_hickory_overalls', hat: 'hat_xm24_drivers_cap', hair: 'hair_ponytail', face: 'face_xm24_all_aboard' }),
      L('male', { shirt: 'shirt_jl25_garrison_coatee', pants: 'pants_jeans', hat: 'hat_cowboy', face: 'face_cool', belt: 'belt_leather' }),
      L('female', { shirt: 'shirt_xm22_fair_isle', pants: 'pants_xm22_snow_pants', hat: 'hat_xm26_trapper', hair: 'hair_bob', face: 'face_grin' }),
      L('male', { shirt: 'shirt_jl26_continental_coat', pants: 'pants_xm24_hickory_overalls', hair: 'hair_xm24_soot_crop', face: 'face_xm24_sooty_grin', back: 'back_xm24_little_engine' }),
      L('female', { shirt: 'shirt_hawaiian', pants: 'pants_jl23_jorts', hat: 'hat_visor', hair: 'hair_swept', face: 'face_wink' })
    ],
    // ------------------------------------------------ Sky Sprint
    sprint_red: [
      L('male', { shirt: 'shirt_tee_red', pants: 'pants_neon', hat: 'hat_hw25_cannonball_helmet', face: 'face_sp25_out_of_breath' }),
      L('female', { shirt: 'shirt_ny24_pyro_vest', pants: 'pants_shorts', hat: 'hat_ny24_rocket_beanie', hair: 'hair_ponytail', face: 'face_grin', back: 'back_jetpack' }),
      L('male', { shirt: 'shirt_xm26_expedition_parka', pants: 'pants_shorts', hat: 'hat_propeller', face: 'face_ny22_blower' }),
      L('female', { shirt: 'shirt_hw25_ringmaster_coat', pants: 'pants_neon', hair: 'hair_hw25_clown_puffs', face: 'face_sp22_lucky_wink', back: 'back_ny24_smoke_wings' }),
      L('male', { shirt: 'shirt_tee_red', pants: 'pants_jl23_jorts', hat: 'hat_party', hair: 'hair_spikes', face: 'face_shock', back: 'back_cape' }),
      L('female', { shirt: 'shirt_burger', pants: 'pants_shorts', hat: 'hat_jl22_star_shades', hair: 'hair_bunches', face: 'face_jl22_ooh_aah' })
    ],
    sprint_blue: [
      L('male', { shirt: 'shirt_hoodie_blue', pants: 'pants_neon', hat: 'hat_visor', face: 'face_cool' }),
      L('female', { shirt: 'shirt_hawaiian', pants: 'pants_jl23_jorts', hat: 'hat_sp26_whirligig_beanie', hair: 'hair_bunches', face: 'face_grin' }),
      L('male', { shirt: 'shirt_jl22_spangled_tank', pants: 'pants_jl22_star_shorts', hat: 'hat_snow_cap', face: 'face_sp25_out_of_breath', back: 'back_jetpack' }),
      L('female', { shirt: 'shirt_xm22_fair_isle', pants: 'pants_xm22_snow_pants', hat: 'hat_ny22_dawn_visor', hair: 'hair_long', face: 'face_wink' }),
      L('male', { shirt: 'shirt_ny26_silver_sequin', pants: 'pants_neon', hair: 'hair_ny25_neon_sideshave', face: 'face_ny25_pixel_smile', back: 'back_ny25_neon_wings' }),
      L('female', { shirt: 'shirt_hoodie_blue', pants: 'pants_sp23_puddle_jumpers', hat: 'hat_propeller', hair: 'hair_buns', face: 'face_shock' })
    ],
    // ------------------------------------------------ Plunder Bay
    pirate_red: [
      L('male', { shirt: 'shirt_hw25_ringmaster_coat', pants: 'pants_ea26_court_breeches', hat: 'hat_pirate', face: 'face_sp22_gold_fever', belt: 'belt_sash' }),
      L('female', { shirt: 'shirt_stripes', pants: 'pants_shorts', hat: 'hat_bandana', hair: 'hair_long', face: 'face_wink', belt: 'belt_sash' }),
      L('male', { shirt: 'shirt_hw26_harvest_flannel', pants: 'pants_jl26_buff_breeches', hat: 'hat_bandana', face: 'face_angry', belt: 'belt_ea26_jewelled_belt', back: 'back_sp23_sack_of_gold' }),
      L('female', { shirt: 'shirt_ea24_hatchery_flannel', pants: 'pants_sp22_lep_breeches', hat: 'hat_pirate', hair: 'hair_waves', face: 'face_grin', belt: 'belt_sp26_trick_belt' }),
      L('male', { shirt: 'shirt_tee_red', pants: 'pants_cargo', hat: 'hat_ny24_firecracker_fez', hair: 'hair_hw25_strongman_handlebar', face: 'face_cool', belt: 'belt_sash' }),
      L('female', { shirt: 'shirt_hw25_ringmaster_coat', pants: 'pants_jl26_buff_breeches', hair: 'hair_ponytail', hat: 'hat_ny23_masquerade', face: 'face_sp22_gold_fever', back: 'back_cape' })
    ],
    pirate_blue: [
      L('male', { shirt: 'shirt_jl25_garrison_coatee', pants: 'pants_jl26_buff_breeches', hat: 'hat_pirate', face: 'face_angry', belt: 'belt_ea26_jewelled_belt' }),
      L('female', { shirt: 'shirt_stripes', pants: 'pants_jl23_jorts', hat: 'hat_bucket', hair: 'hair_bunches', face: 'face_grin', belt: 'belt_leather' }),
      L('male', { shirt: 'shirt_jl26_continental_coat', pants: 'pants_ea26_court_breeches', hat: 'hat_pirate', hair: 'hair_long', face: 'face_sp22_gold_fever' }),
      L('female', { shirt: 'shirt_hawaiian', pants: 'pants_shorts', hat: 'hat_jl24_sky_bowler', hair: 'hair_waves', face: 'face_wink', belt: 'belt_sp26_trick_belt' }),
      L('male', { shirt: 'shirt_xm24_conductor_coat', pants: 'pants_jl26_buff_breeches', hat: 'hat_jl25_garrison_shako', face: 'face_cool', belt: 'belt_leather' }),
      L('female', { shirt: 'shirt_hoodie_blue', pants: 'pants_cargo', hat: 'hat_bandana', hair: 'hair_long', face: 'face_angry', back: 'back_sp23_sack_of_gold' })
    ],
    // ------------------------------------------------ Prop Panic: seekers
    seek_red: [
      L('male', { shirt: 'shirt_tee_red', pants: 'pants_jeans', hat: 'hat_ea22_hunt_deerstalker', face: 'face_sp26_wait_for_it' }),
      L('female', { shirt: 'shirt_ea25_chocolatiers_whites', pants: 'pants_ea25_houndstooth', hat: 'hat_sp22_cobblers_loupe', hair: 'hair_bob', face: 'face_shock' }),
      L('male', { shirt: 'shirt_hw25_ringmaster_coat', pants: 'pants_tux', hat: 'hat_hw25_popcorn_head', face: 'face_grin' }),
      L('female', { shirt: 'shirt_jl23_bbq_apron', pants: 'pants_shorts', hat: 'hat_sp23_prism_specs', hair: 'hair_buns', face: 'face_sp24_gift_of_the_gab' })
    ],
    seek_blue: [
      L('male', { shirt: 'shirt_hoodie_blue', pants: 'pants_jeans', hat: 'hat_sp26_spring_specs', hair: 'hair_quiff', face: 'face_shock' }),
      L('female', { shirt: 'shirt_hawaiian', pants: 'pants_jl23_jorts', hat: 'hat_ea22_hunt_deerstalker', hair: 'hair_long', face: 'face_sp26_wait_for_it' }),
      L('male', { shirt: 'shirt_xm22_fair_isle', pants: 'pants_xm22_snow_pants', hat: 'hat_sp22_cobblers_loupe', face: 'face_grin' }),
      L('female', { shirt: 'shirt_xm24_conductor_coat', pants: 'pants_ny22_starlit_slacks', hat: 'hat_jl24_sky_bowler', hair: 'hair_ny23_finger_waves', face: 'face_cat' })
    ],
    // ------------------------------------------------ Whodunit: the guests
    guests: [
      L('male', { shirt: 'shirt_tux', pants: 'pants_tux', hat: 'hat_ea22_hunt_deerstalker', face: 'face_ea26_quite_extraordinary', belt: 'belt_hw24_watch_chain' }, { role: 'detective' }),
      L('female', { shirt: 'shirt_ny23_gala_tailcoat', pants: 'pants_tux', hat: 'hat_ny23_fascinator', hair: 'hair_ny23_finger_waves', face: 'face_ea26_belle_of_the_ball' }),
      L('male', { shirt: 'shirt_hw24_smoking_jacket', pants: 'pants_hw24_pinstripes', hair: 'hair_ny22_midnight_slick', face: 'face_stoic', belt: 'belt_hw24_watch_chain' }),
      L('female', { shirt: 'shirt_hw23_coven_robe', pants: 'pants_hw23_striped_stockings', hat: 'hat_hw24_mourning_veil', hair: 'hair_hw24_victorian_updo', face: 'face_hw24_mourning_kohl' }),
      L('male', { shirt: 'shirt_ny23_gala_tailcoat', pants: 'pants_tux', hat: 'hat_top_hat', hair: 'hair_hw22_undertaker_part', face: 'face_shock' }),
      L('female', { shirt: 'shirt_ea26_order_of_the_egg', pants: 'pants_ea26_court_breeches', hat: 'hat_ea26_plume_fascinator', hair: 'hair_ea26_chignon', face: 'face_shock' }),
      L('male', { shirt: 'shirt_xm24_conductor_coat', pants: 'pants_tux', hat: 'hat_ny23_sequin_fedora', face: 'face_cool' }),
      L('female', { shirt: 'shirt_jl26_continental_coat', pants: 'pants_jl26_buff_breeches', hat: 'hat_ny26_silver_bowler', hair: 'hair_bob', face: 'face_wink' })
    ],
    culprit: [
      L('male', { shirt: 'shirt_tux', pants: 'pants_hw24_pinstripes', hat: 'hat_ny23_masquerade', hair: 'hair_ny22_midnight_slick', face: 'face_hw26_hollow_eyes', back: 'back_nightwing_cloak' }),
      L('female', { shirt: 'shirt_ny23_gala_tailcoat', pants: 'pants_tux', hat: 'hat_ny23_masquerade', hair: 'hair_hw24_victorian_updo', face: 'face_hw24_possessed', back: 'back_nightwing_cloak' })
    ]
  };

  /* Pets: each species in a wardrobe that suits it. */
  var PETS = {
    ember_hero: { species: 'ember', items: { back: 'pet_back_cape', face: 'pet_face_plaster' } },
    ember_sport: { species: 'ember', items: { top: 'pet_top_jersey', pin: 'pet_pin_star' } },
    pixel_jet: { species: 'pixel', items: { back: 'pet_back_jetpack', face: 'pet_face_stars' } },
    pixel_king: { species: 'pixel', items: { hat: 'pet_hat_crown', neck: 'pet_neck_bell' } },
    luna_witch: { species: 'luna', items: { hat: 'pet_hat_witch', top: 'pet_top_starry', pin: 'pet_pin_moon' } },
    luna_dapper: { species: 'luna', items: { neck: 'pet_neck_bowtie', face: 'pet_face_monocle' } },
    mochi_fairy: { species: 'mochi', items: { back: 'pet_back_wings', neck: 'pet_neck_ruff' } },
    mochi_sailor: { species: 'mochi', items: { top: 'pet_top_sailor', hat: 'pet_hat_beret' } },
    fern_frog: { species: 'fern', items: { hat: 'pet_hat_frog', neck: 'pet_neck_scarf' } },
    fern_rain: { species: 'fern', items: { top: 'pet_top_raincoat', face: 'pet_face_specs' } },
    ember_scarf: { species: 'ember', items: { neck: 'pet_neck_scarf', back: 'pet_back_backpack' } },
    mochi_pearls: { species: 'mochi', items: { neck: 'pet_neck_pearls', hat: 'pet_hat_straw' } }
  };
  var PET_SETS = {
    action: ['ember_hero', 'pixel_jet', 'fern_frog', 'mochi_fairy', 'luna_witch', 'ember_sport', 'pixel_king', 'fern_rain'],
    pirate: ['mochi_sailor', 'ember_scarf', 'pixel_king', 'fern_frog', 'luna_witch', 'ember_hero'],
    mystery: ['luna_dapper', 'mochi_pearls', 'luna_witch', 'pixel_king', 'fern_rain'],
    race: ['pixel_jet', 'ember_sport', 'mochi_fairy', 'fern_frog', 'ember_hero', 'luna_witch']
  };

  /* A seeded hand of ``n`` from ``list``, never the same twice until it
     has dealt them all. */
  function deal(list, n, r) {
    var order = list.map(function (x, i) { return i; });
    for (var i = order.length - 1; i > 0; i--) {
      var j = Math.floor(r() * (i + 1)), t = order[i];
      order[i] = order[j]; order[j] = t;
    }
    var out = [];
    for (var k = 0; k < n; k++) out.push(list[order[k % order.length]]);
    return out;
  }

  global.Looks = { LOOKS: LOOKS, PETS: PETS, PET_SETS: PET_SETS, deal: deal };
})(window);
