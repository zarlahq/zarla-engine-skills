# Prompts

Swap the [BRACKETS]. Run the image prompts in one Gemini chat, in order.

## Templates

### 1. Hero
```
Using Nano Banana, generate an ultra-photorealistic commercial studio product photograph of a [LOOK, e.g. sleek matte-black woven carbon-fiber] [PRODUCT] with [ACCENT DETAIL]. Centered floating hero angle (3/4 front view), crisp directional rim lighting showing the [MATERIAL] texture, dramatic luxury studio lighting, isolated on a pure seamless pitch-black #000000 background. No text, no logos, no shadows on the floor, ultra-sharp commercial product render, 16:9 widescreen composition with generous dark space around the product.
```

### 2. Side profile
```
Using the exact same [PRODUCT] from the previous image, show a crisp direct side profile view on a pure seamless pitch-black #000000 background. Studio rim lighting emphasizing [SHAPE FEATURES]. Ultra-sharp 16:9 commercial product photography, no text.
```

### 3. Macro
```
Extreme macro close-up commercial photograph of the exact same [PRODUCT], focusing tightly on [TEXTURE AND DETAILS]. Shallow depth of field, moody rim lighting on a pure black background, luxury industrial design aesthetic, 16:9.
```

### 4. Lifestyle
```
Cinematic editorial photograph of [A PERSON DOING THE ACTIVITY] using the exact same [PRODUCT], in [PLACE] at [TIME OF DAY]. Moody dark contrast, dramatic motion blur in the background, tack-sharp focus on the product, luxury campaign photography, 16:9.
```

### 5. Second colourway
```
Keep the exact same [PRODUCT] shape, details, camera angle, and pure pitch-black #000000 studio background from the hero image, but recolor [THE MAIN SURFACE] to [NEW FINISH] while keeping [WHAT STAYS]. Identical lighting and composition, 16:9.
```

### 6. Teardown video (attach the hero image, landscape)
```
Smooth, slow-motion Apple-style commercial 3D product teardown animation starting from the exact intact [PRODUCT] centered on a pure pitch-black #000000 background. The product slowly rotates 15 degrees and cleanly separates outward along precision axes into distinct floating engineering layers: [LAYER 1 and where it moves], [LAYER 2], [LAYER 3], and [SMALL PARTS] separate cleanly. Controlled mechanical precision, zero chaotic debris, studio rim lighting, silky-smooth continuous camera glide, pure #000000 black background throughout.
```

For products with no inner layers (clothing, a bottle, furniture), replace the separating action with a slow turntable rotation, or with parts assembling into the finished product.

## Worked example: a cycling helmet (the prompts from the original build)

APEX AERO is a made-up brand for a concept page. MIPS is a real company's safety system: name a real technology only for a product that has it.

**Hero**
> Using nano banana 3 generate an Ultra-photorealistic commercial studio product photography of a sleek matte-black woven carbon-fiber aerodynamic cycling helmet with subtle electric-amber internal MIPS safety accents and sculpted aero air vents. Centered floating hero angle (3/4 front view), crisp directional rim lighting illuminating the carbon-fiber weave, dramatic luxury automotive studio lighting, isolated on a pure seamless pitch-black #000000 background. No text, no logos, no shadows on the floor, 8K ultra-sharp commercial product render, 16:9 widescreen composition with generous dark space around the helmet.

**Side**
> Using the exact same matte-black carbon-fiber cycling helmet with electric-amber accents from the previous image, show a crisp direct side profile view on a pure seamless pitch-black #000000 background. Studio rim lighting emphasizing the aerodynamic tail, sculpted air intake channels, and minimalist matte buckle strap. Ultra-sharp 16:9 commercial product photography, no text.

**Macro**
> Extreme macro close-up commercial photograph of the exact same matte-black woven carbon-fiber cycling helmet, focusing tightly on the precision carbon weave texture, aerodynamic front intake vent, and subtle electric-amber inner MIPS cradle. Shallow depth of field, moody rim lighting on a pure black background, luxury industrial design aesthetic, 16:9.

**Lifestyle**
> Cinematic editorial cycling photograph of a road cyclist wearing the exact same matte-black carbon-fiber cycling helmet with subtle electric-amber accents, riding fast along a misty mountain highway at blue-hour dawn. Moody dark contrast, dramatic motion blur in the background, tack-sharp focus on the helmet, luxury athletic campaign photography, 16:9.

**Colourway**
> Keep the exact same helmet shape, vents, camera angle, and pure pitch-black #000000 studio background from the hero image, but recolor the outer carbon shell to matte pearl-white titanium while keeping the inner vents matte black and subtle electric-amber accents. Identical lighting and composition, 16:9.

**Teardown video**
> Smooth, slow-motion Apple-style commercial 3D product teardown animation starting from the exact intact matte-black carbon-fiber cycling helmet centered on a pure pitch-black #000000 background. The helmet slowly rotates 15 degrees and cleanly separates outward along precision axes into distinct floating engineering layers: the glossy-rimmed outer carbon-fiber shell lifts upward, the sculpted black EPS impact-absorption foam core stays centered, the bright electric-amber MIPS rotational safety liner floats slightly downward, and the magnetic chin strap and aero vent inserts separate cleanly. Controlled mechanical precision, zero chaotic debris, studio rim lighting, silky-smooth continuous camera glide, pure #000000 black background throughout.

**Build request to Claude**
> I've added a studio exploding bike helmet video (helmet_exploded.mp4) and matching product photography generated with Nano Banana 3 into this folder. Build an ultra-premium, Apple-style 3D scroll-driven e-commerce landing page for a flagship performance cycling helmet brand called APEX AERO (Model: APEX AERO CARBON-01, Price: $289).

**Publish request to Claude**
> This looks awesome. Now let's push this APEX AERO website live using Zarla so it's not stuck on localhost.
> 1. Publish the site live through Zarla (publish_site) with clean hosting and SSL.
> 2. Configure complete SEO metadata (update_seo) — optimized page title, meta description, Open Graph tags, and Product/LocalBusiness schema for "Apex Aero Carbon Cycling Helmet".
> 3. Connect the pre-order / contact form to Zarla's live lead inbox so every customer submission actually lands in the business dashboard.
> 4. Give me the live public Zarla URL so I can open it in Chrome right now.

The two tool names in that request are from the day of the build and are not on the Zarla Engine connector. Ask for the outcome instead (a private preview, the page title and description, the form delivering to Contacts) and let Claude use the tools the connector offers now. Claude sends the site and gives back a private preview link; the owner presses Go live on Zarla, and the live address exists only after that.
