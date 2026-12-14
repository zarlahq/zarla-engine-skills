# Two worked examples

Two builds made with this workflow, one a fictional demonstration and one a real business. They're as different as possible, to show one process producing different structures. Use them for judgment, not as templates to copy.

## A. Architectural design and custom-home studio (fictional demonstration)

**Type:** service business. The visitor should enquire about a project.

**Cover film:** a white plaster architectural model of a modern hillside house on an oak table. The camera pushes in, and the model becomes the real full-scale house at golden hour: the tabletop turns into grassy terraces, model pines become real pines, the plaster becomes board-formed concrete, cedar and glass. The first single-clip attempt was refined by rendering it in legs (approach, model becomes real, full-scale reveal), each starting from the previous leg's real last frame, with every seam checked.

Prompt lines that mattered: "the house's geometry never changes: walls, cantilever, window placement, roof edge and proportions stay rigid and locked; only materials and surroundings transform", and "locked exposure and white balance, consistent warm golden backlight". The first attempt dissolved the studio walls into sky for about a second. Naming exactly what turns into what fixed it.

**Page:** cover film with the studio name and one line, approach, one concept house ("a concept study, not a built project"), a four-step process, then the enquiry form.

**Form:** name, email, phone, where the land is, project type (new home, renovation, land not yet bought, something else), ideal start, and a message about the land and how they live. It has a thank-you page in the site's design.

**Honesty:** the footer says the studio is fictional, the imagery is AI-generated, and no real clients, projects or testimonials are shown.

**Lesson:** a smooth-scroll library felt fine in the local preview but made the live site hard to scroll on Zarla. It came out, and the scroll engine works without one.

## B. Family-owned specialty coffee roaster and café (real business, owner's OK)

**Type:** place to visit. Main actions: Shop beans (their existing store), Order ahead (their existing ordering page) and Locations, all as buttons in the nav. The owners chose no form for this site. With the skill as written, offer one for catering or wholesale.

**Five films, all made from photos of the real café, box, building and car:**
1. **Cover:** the doodle-covered coffee box opens, a miniature of the café rises out of it, and the camera dives into the real long room. The title appears near the end of the scroll.
2. **Brew:** beans tumble, then espresso, then latte art, then an iced coffee bloom. Timing keys give the latte art more scroll.
3. **The building:** the cream-brick storefront with its three arched windows.
4. **The car:** the brand's vintage car outside the café, from day to blue hour. On phones it uses `band` so the whole car stays in view.
5. **Closing:** a model of the building glowing in every window, floating to the right of the locations and hours on desktop and above them on phones.

**Search and trust:** name, address, phone and hours as text, LocalBusiness JSON-LD with only confirmed facts, and a small line saying the scenes were "animated with AI from photos of the real box and cafe". Hours and phone numbers are the family's to confirm before the site goes live, and the build kept a list of what was still open.

**Size:** the home page alone was about 25 MB and 122 files. The full site with five films was 258 files, inside Zarla's limits.

**Lesson:** real photos as Higgsfield references made the films unmistakably this business. The door lettering and the car came out accurate. Hands, faces and close-up text were kept out of every film.
