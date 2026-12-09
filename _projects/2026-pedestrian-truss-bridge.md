---
layout: project
title: Lightweight Pedestrian Truss Bridge
description: Designing the lightest planar truss that carries 30 kN across a 12 m Ithaca gorge with a factor of safety of 2 and under 25 mm of sag.
technologies:
  - Statics
  - Mechanics of Solids
  - Python
featured: true
image: /assets/images/truss-hero.svg
imagealt: Six-panel aluminum Pratt truss, 12 m span and 2 m deep, with members color-coded by tube size
---

<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>

## Executive summary

My final design is a **six-panel Pratt truss, 2.0 m deep, built from 6061-T6 aluminum round tube**. Two identical trusses, one on each side of a 2.0 m deck, carry the 30 kN pedestrian load across the 12 m gorge. Together they weigh **65.2 kg**. The weakest member has a factor of safety of **η = 2.02** against buckling, and midspan deflection under full load plus self-weight is **14.8 mm**, comfortably under the 25 mm limit.

Two decisions did most of the work. Switching from steel to aluminum cut the mass by more than 4x, and dropping the truss to the minimum allowed height of 2.0 m saved another 14%. After that, I compared truss types and panel counts, and the simple six-panel Pratt came out lightest.

| Requirement | Spec | Final design |
|---|---|---|
| Span | 12 m | 12.0 m |
| Truss height | 2.0 to 3.0 m | 2.0 m |
| Bridge width | 2.0 m | 2.0 m (two trusses) |
| Load | 30 kN uniform | 30 kN uniform, plus self-weight |
| Factor of safety | at least 2.0 | 2.02 minimum |
| Midspan deflection | at most 25 mm | 14.8 mm |
| Supports | pin and roller | pin at B0, roller at B6 |
| Total truss mass | minimize | 65.2 kg |

## Design objectives and assumptions

The goal is minimum truss mass, subject to η ≥ 2.0 on every member, midspan deflection ≤ 25 mm, and a rigid, symmetric, planar truss with straight members and pin joints.

The assumptions I made, and why:

- **Load path.** The deck sits on floor beams that span between the two trusses and rest on the bottom-chord joints. Each truss takes half the load, 15 kN, spread uniformly over 12 m, which is 1.25 kN/m. Each bottom joint picks up the load from half a panel on either side: 2.5 kN at each interior joint and 1.25 kN at each end joint.
- **Self-weight.** Each member's weight is split in half onto its two end joints. The deck and floor beams aren't included, since the spec only asks for the truss members.
- **Sign convention.** Every member starts out assumed to be in tension. A negative answer means compression.
- **Buckling.** All members are pinned at both ends, so I use Euler buckling with the full member length.
- **Slenderness limits.** L/r ≤ 200 for any member that sees compression, and L/r ≤ 300 for tension-only members. These are standard practice limits that keep members from being floppy, and they ended up sizing several of the small members.
- **Member groups.** Every member in a group (top chord, bottom chord, end posts, verticals, diagonals) gets the same tube. That's five part types instead of 21 custom ones.

## Initial sketches and candidate geometry

The spec requires a rigid truss, which in practice means building everything out of triangles. I split the span into panels and braced each panel with a diagonal. The three standard patterns differ only in which way the diagonals lean:

![Pratt, Howe and Warren candidate trusses]({{ "/assets/images/truss-candidates.png" | relative_url }})

My prediction going in was that the Pratt would win, because of buckling. A member in tension just has to not yield. A member in compression can buckle, and buckling load drops with 1/L², so long members are expensive in compression. Under a downward load, the Pratt's long diagonals are in tension and its short verticals are in compression. The Howe does the opposite, putting the long diagonals in compression. The iteration section below confirms the prediction.

**Rigidity check.** For a simple truss to be rigid and solvable by statics alone, m + r = 2j. For the final design, with 21 members, 3 reactions and 12 joints:

$$m + r = 21 + 3 = 24 = 2(12) = 2j \ \checkmark$$

## Final geometry (dimensioned drawing)

![Dimensioned final truss drawing]({{ "/assets/images/truss-final-drawing.png" | relative_url }})

- The bottom chord has joints B0 to B6 every 2.0 m, and the top chord has joints T1 to T5 directly above B1 to B5.
- The end posts run from the supports up to T1 and T5. They and the diagonals sit at arctan(2.0/2.0) = 45°.
- Member lengths are 2.000 m for the chords and verticals, and 2.828 m for the diagonals and end posts.

## Free-body diagram and reactions

![Free-body diagram of one truss]({{ "/assets/images/truss-fbd.png" | relative_url }})

With no horizontal loads, $$A_x = 0$$. The loading is symmetric, so the two supports split the total vertical load (15 kN of deck load plus 320 N of self-weight) evenly:

$$ \sum M_{B0} = 0: \quad B_y(12) - \sum_i P_i x_i = 0 $$

$$ A_y = B_y = \frac{15.000 + 0.320}{2} = 7.660 \text{ kN} $$

Self-weight adds only about 2% to the load, but it's included in every check below, as the spec requires.

## Member force analysis (method of joints)

I wrote ΣF<sub>x</sub> = 0 and ΣF<sub>y</sub> = 0 at all 12 joints and solved the 24 equations together. That's the same method of joints we use by hand, just solved all at once instead of marching joint to joint. Two joints worked out in full:

![Joint free-body diagrams at B0 and T1]({{ "/assets/images/truss-joint-fbds.png" | relative_url }})

**Joint B0.** Here $$\theta = \arctan(2.0/2.0) = 45^\circ$$. The joint load is the 1.25 kN deck load plus half the weight of each member attached to B0:

$$ P_0 = 1.250 + \frac{0.0066 + 0.0453}{2} = 1.276 \text{ kN} $$

$$ \sum F_y = 0: \quad A_y - P_0 + F_{B0T1}\sin\theta = 0 $$

$$ 7.660 - 1.276 + F_{B0T1}(0.7071) = 0 \quad\Rightarrow\quad F_{B0T1} = -9.028 \text{ kN (C)} $$

$$ \sum F_x = 0: \quad F_{B0B1} + F_{B0T1}\cos\theta = 0 $$

$$ F_{B0B1} + (-9.028)(0.7071) = 0 \quad\Rightarrow\quad F_{B0B1} = +6.384 \text{ kN (T)} $$

**Section check at midspan.** I cut through T2–T3, T2–B3 and B2–B3 (just left of midspan) and took moments about B3. That eliminates the other two cut members and leaves only the top chord:

$$ M_{B3} = A_y(6) - \sum_{x_i<6} P_i(6 - x_i) = 22.975 \text{ kN·m} $$

$$ \sum M_{B3} = 0: \quad F_{T2T3}(2.0) + 22.975 = 0 \quad\Rightarrow\quad F_{T2T3} = -11.488 \text{ kN (C)} $$

That matches the method-of-joints result exactly.

![Member forces under full load]({{ "/assets/images/truss-forces-full.png" | relative_url }})

The pattern is the textbook Pratt result:

- **Top chord:** all compression, peaking at 11.49 kN at midspan.
- **Bottom chord:** all tension, peaking at 10.21 kN.
- **Diagonals:** all tension, largest near the supports.
- **Verticals:** the two inner verticals carry light compression. B1–T1 and B5–T5 are hangers, in tension, carrying their joint loads up into the top chord. The center vertical B3–T3 is a zero-force member except for a few newtons of self-weight.

### Full member force table (one truss)

Forces include self-weight. n is the virtual force from the unit-load method, explained in the deflection section.

| Member | Group | L (m) | Force N (kN) | T/C | Stress (MPa) | Virtual force n |
|---|---|---|---|---|---|---|
| B0–B1 | Bottom chord | 2.000 | +6.384 | T | +51.8 | +0.5000 |
| B1–B2 | Bottom chord | 2.000 | +6.384 | T | +51.8 | +0.5000 |
| B2–B3 | Bottom chord | 2.000 | +10.212 | T | +82.9 | +1.0000 |
| B3–B4 | Bottom chord | 2.000 | +10.212 | T | +82.9 | +1.0000 |
| B4–B5 | Bottom chord | 2.000 | +6.384 | T | +51.8 | +0.5000 |
| B5–B6 | Bottom chord | 2.000 | +6.384 | T | +51.8 | +0.5000 |
| T1–T2 | Top chord | 2.000 | -10.212 | C | -21.5 | -1.0000 |
| T2–T3 | Top chord | 2.000 | -11.488 | C | -24.2 | -1.5000 |
| T3–T4 | Top chord | 2.000 | -11.488 | C | -24.2 | -1.5000 |
| T4–T5 | Top chord | 2.000 | -10.212 | C | -21.5 | -1.0000 |
| B0–T1 | End posts | 2.828 | -9.028 | C | -15.0 | -0.7071 |
| B6–T5 | End posts | 2.828 | -9.028 | C | -15.0 | -0.7071 |
| B1–T1 | Verticals | 2.000 | +2.511 | T | +16.1 | +0.0000 |
| B2–T2 | Verticals | 2.000 | -1.311 | C | -8.4 | -0.5000 |
| B3–T3 | Verticals | 2.000 | -0.029 | ~0 | -0.2 | +0.0000 |
| B4–T4 | Verticals | 2.000 | -1.311 | C | -8.4 | -0.5000 |
| B5–T5 | Verticals | 2.000 | +2.511 | T | +16.1 | +0.0000 |
| T1–B2 | Diagonals | 2.828 | +5.413 | T | +34.7 | +0.7071 |
| T2–B3 | Diagonals | 2.828 | +1.804 | T | +11.6 | +0.7071 |
| B3–T4 | Diagonals | 2.828 | +1.804 | T | +11.6 | +0.7071 |
| B4–T5 | Diagonals | 2.828 | +5.413 | T | +34.7 | +0.7071 |

## Material and cross-section selection

### Material

I ranked every metal in my textbook's material properties table by three ratios. Each ratio says how much a member's performance is worth per unit of weight (US customary units, as in the table, with γ the specific weight in lb/in³):

- **σ<sub>y</sub>/γ** for tension members (strength per weight)
- **E/γ** for deflection (stiffness per weight)
- **√E/γ** for compression members, because buckling depends on E and on how big the section is, so a larger, lighter tube wins

| Material | σ<sub>y</sub> (ksi) | E (10⁶ psi) | γ (lb/in³) | σ<sub>y</sub>/γ | E/γ | √E/γ |
|---|---|---|---|---|---|---|
| Ti 6Al-4V | 120 | 16.5 | 0.161 | 745 | 102 | 25.2 |
| Al 7075-T6 | 73 | 10.4 | 0.101 | 723 | 103 | 31.9 |
| Al 2014-T6 | 58 | 10.9 | 0.101 | 574 | 108 | 32.7 |
| Mg AZ80 | 36 | 6.5 | 0.065 | 554 | 100 | 39.2 |
| **Al 6061-T6** | **35** | **10.1** | **0.098** | **357** | **103** | **32.4** |
| A709 Gr. 100 steel | 100 | 29 | 0.284 | 352 | 102 | 19.0 |
| A992 Gr. 50 steel | 50 | 29 | 0.284 | 176 | 102 | 19.0 |
| A36 steel | 36 | 29 | 0.284 | 127 | 102 | 19.0 |
| Douglas fir | n/a | 1.9 | 0.017 | n/a | 112 | 81.1 |

The key observation is that **strength almost never governs this design**. The forces are small (11.5 kN at most), so most members are sized by buckling or by the slenderness limits. That makes the strength column the least important one. On stiffness and buckling, 6061-T6 ties the strongest aluminum alloys and beats every steel. From there, practical considerations narrowed the field:

- **Mg AZ80, Al 7075-T6, Al 2014-T6:** poor corrosion resistance outdoors, and the two aluminum alloys are difficult to weld. That's a bad fit for a bridge in a wet gorge.
- **Titanium:** very expensive, and its high strength would go unused here.
- **Douglas fir:** best on paper for buckling, but the table gives no tension yield value, wood rots in wet conditions, and practical lumber sizes (a 2×4 is about 1.6 kg/m) weigh more than the aluminum tubes I ended up using.
- **Steel:** competitive per pound on stiffness, but three times as dense. The smallest standard steel tube is far stronger than these members need, so it carries mass that does nothing (see iteration 1 below).

That leaves **6061-T6 aluminum**: the standard structural aluminum, corrosion resistant, weldable, and tied for best on the properties that govern. I used the textbook values throughout: σ<sub>y</sub> = 35 ksi (241 MPa), E = 10.1 × 10⁶ psi (69.6 GPa), and γ = 0.098 lb/in³ (ρ = 2713 kg/m³).

### Cross-section

I used **round tube**. A tube has the same moment of inertia about every axis, so it has no weak buckling direction, and it puts its material far from the center, which is what resists buckling. Its properties come straight from the textbook formulas:

$$ A = \frac{\pi}{4}\left(D^2 - d^2\right), \qquad I = \frac{\pi}{64}\left(D^4 - d^4\right), \qquad r = \sqrt{I/A} $$

All sizes come from standard, commercially available 6061-T6 tube (outside diameter × wall thickness, in inches).

For comparison, here are the lightest rolled shapes in my textbook's tables, applied to every member (47.0 m of members per truss):

| Shape | Weight | Mass, both trusses | L/r on a 2.83 m end post |
|---|---|---|---|
| W4×13 | 19.4 kg/m | 1,817 kg | 111 |
| S3×5.7 | 8.5 kg/m | 797 kg | 215 (fails the 200 limit) |
| C3×4.1 | 6.1 kg/m | 573 kg | 280 (fails the 200 limit) |
| **Aluminum tube (final)** | | **65.2 kg** | **132** |

The rolled shapes are made for building-scale loads. Even the smallest is 9 to 28 times heavier than what this bridge needs, and the light ones have such a weak axis that they fail the slenderness limit anyway.

### Stress and buckling checks

Every member is checked with whichever failure mode comes first:

Tension:

$$ \eta = \frac{\sigma_y A}{F} \ge 2.0 $$

Compression (buckle or yield, whichever is lower):

$$ P_{cr} = \frac{\pi^2 E I}{L^2}, \qquad \eta = \frac{\min\left(P_{cr},\ \sigma_y A\right)}{F} \ge 2.0 $$

**Worked example, the governing member:** top chord T2–T3, a 2.000" OD × 0.125" wall tube with I = 135,280 mm⁴ and L = 2.0 m, carrying F = −11.49 kN.

$$ P_{cr} = \frac{\pi^2 (69.6\times10^9)(135{,}280\times10^{-12})}{(2.0)^2} = 23.24 \text{ kN} $$

$$ \sigma_y A = (241\times10^6)(475.0\times10^{-6}) = 114.6 \text{ kN} $$

$$ \eta = \frac{23.24}{11.49} = 2.02 \ \ge 2.0 \ \checkmark $$

Buckling governs by a wide margin. Every lighter tube on the list fails here. For example, the same 2.000" diameter with a thinner 0.065" wall only reaches P<sub>cr</sub> = 13.24 kN (η = 1.15).

**Governing check for each member group:**

| Group | Tube (6061-T6) | A (mm²) | I (mm⁴) | r (mm) | Critical member | Force (kN) | L/r | Governs | Capacity (kN) | η |
|---|---|---|---|---|---|---|---|---|---|---|
| Top chord | 2.000" OD x 0.125" wall | 475.0 | 135280 | 16.88 | T2–T3 | -11.49 | 119 | Euler buckling | 23.24 | 2.02 |
| End posts | 2.500" OD x 0.125" wall | 601.7 | 274471 | 21.36 | B0–T1 | -9.03 | 132 | Euler buckling | 23.58 | 2.61 |
| Bottom chord | 1.000" OD x 0.065" wall | 123.2 | 8726 | 8.42 | B2–B3 | +10.21 | 238 | yield (tension) | 29.73 | 2.91 |
| Verticals | 1.250" OD x 0.065" wall | 156.1 | 17732 | 10.66 | B2–T2 | -1.31 | 188 | Euler buckling | 3.05 | 2.32 |
| Diagonals | 1.250" OD x 0.065" wall | 156.1 | 17732 | 10.66 | T1–B2 | +5.41 | 265 | yield (tension) | 37.67 | 6.96 |

Several groups have η well above 2. That isn't padding. It's because the next smaller tube fails something: the diagonals are sized by the L/r ≤ 300 tension limit, and the bottom chord already uses the smallest tube on the list.

## Vertical deflection (unit-load method)

To find the midspan deflection, I used the unit-load (virtual work) method. I apply an imaginary 1 kN load straight down at midspan (B3), with no other loads, and solve the truss again for a set of virtual member forces $$n_i$$. External virtual work $$1 \cdot \delta$$ equals the internal virtual work summed over all members:

$$ 1 \cdot \delta = \sum_i \frac{N_i\, n_i\, L_i}{A_i E} $$

Here $$N_i$$ are the real member forces (full load plus self-weight). Each $$n_i$$ tells you how much that member's stretch counts toward the sag at B3, so a member with $$n = 0$$ adds nothing, however hard it's loaded.

![Virtual member forces from a unit load at midspan]({{ "/assets/images/truss-unit-load.png" | relative_url }})

Example term, bottom chord B2–B3 (N = +10.21 kN, n = +1.0, L = 2.0 m, A = 123.2 mm²):

$$ \frac{N n L}{A E} = \frac{(10{,}212)(1.0)(2.0)}{(123.2\times10^{-6})(69.6\times10^9)} = 0.002381 \text{ m} = 2.38 \text{ mm} $$

Contribution by member group:

| Group | Σ N·n·L / (A·E) (mm) |
|---|---|
| Top chord | 3.32 |
| End posts | 0.86 |
| Bottom chord | 7.74 |
| Verticals | 0.24 |
| Diagonals | 2.66 |
| **Total** | **14.82** |

$$ \delta_{mid} = 14.8 \text{ mm} \ \le 25 \text{ mm} \ \checkmark $$

The chords account for about three quarters of the total, since they carry the biggest real forces and the biggest virtual forces. If deflection were the problem, bigger chords would be the first fix.

**Cross-check.** I also solved the same truss with the direct stiffness method: each member treated as an axial spring of stiffness EA/L, assembled into one system and solved for the joint displacements. It gave the same midspan deflection to within a micrometer and the same member forces to within 10⁻¹⁰ N.

## Total structural mass

$$ m = \sum_i \rho A_i L_i $$

| Group | Tube | Members per truss | Length per truss (m) | Mass per truss (kg) |
|---|---|---|---|---|
| Top chord | 2.000" OD x 0.125" wall | 4 | 8.00 | 10.31 |
| End posts | 2.500" OD x 0.125" wall | 2 | 5.66 | 9.23 |
| Bottom chord | 1.000" OD x 0.065" wall | 6 | 12.00 | 4.01 |
| Verticals | 1.250" OD x 0.065" wall | 5 | 10.00 | 4.23 |
| Diagonals | 1.250" OD x 0.065" wall | 4 | 11.31 | 4.79 |
| **One truss** | | 21 | 46.97 | **32.58** |
| **Both trusses** | | 42 | 93.94 | **65.2** |

Self-weight per truss: $$ W = m g = 32.58(9.81) = 320 \text{ N} $$. Since the member sizes set the weight and the weight changes the forces, I iterated: size the members, add their weight as joint loads, re-solve, and re-size. It converged in two passes without any tube size changing.

## Comparison of design iterations

Each iteration changes one thing, so the effect of each decision is visible on its own.

![Mass of each design iteration]({{ "/assets/images/truss-iterations.png" | relative_url }})

| Iteration | Material | Members per truss | Mass, both trusses (kg) | Midspan δ (mm) | Min η |
|---|---|---|---|---|---|
| 1. Pratt, 6 panels, h 2.5 m, steel tube | Steel tube (50 ksi) | 21 | 350.8 | 2.3 | 2.38 |
| 2. Same geometry, 6061-T6 aluminum | 6061-T6 Al | 21 | 75.5 | 10.2 | 2.24 |
| 3a. Aluminum Pratt, h 3.0 m | 6061-T6 Al | 21 | 92.7 | 7.9 | 3.01 |
| **3b. Aluminum Pratt, h 2.0 m (final)** | 6061-T6 Al | 21 | 65.2 | 14.8 | 2.02 |
| 4a. Howe, 6 panels, h 2.0 m | 6061-T6 Al | 21 | 82.9 | 20.7 | 2.13 |
| 4b. Warren, 6 panels, h 2.0 m | 6061-T6 Al | 23 | 76.2 | 15.5 | 2.02 |
| 5a. Pratt, 4 panels, h 2.0 m | 6061-T6 Al | 13 | 74.8 | 12.3 | 2.47 |
| 5b. Pratt, 8 panels, h 2.0 m | 6061-T6 Al | 29 | 66.2 | 18.8 | 2.05 |

**1 to 2, material.** The steel baseline works, but the smallest available steel tube is oversized everywhere. Switching to aluminum, with the same geometry, cut the mass by 4.6x.

**3, height.** I tried both ends of the allowed 2.0 to 3.0 m range. A taller truss lowers the chord forces (F ≈ M/h), but the verticals and diagonals get longer, which makes them harder to keep from buckling and pushes them against the slenderness limits. With loads this small, member length costs more than chord force, so the minimum height of 2.0 m won.

**4, truss type.** At 6 panels and 2.0 m, the Pratt (65.2 kg) beat the Howe (82.9 kg) and the Warren (76.2 kg). This matches the prediction from the sketches: the Howe puts its long diagonals in compression, and the Warren has long diagonals in compression too.

**5, panel count.** Fewer panels means longer members that buckle more easily. More panels means more members and joints. Four panels came in at 74.8 kg, and eight at 66.2 kg, essentially tied with six. I chose **six panels**. It's the lightest of the three, and it has 8 fewer members and 4 fewer joints per truss than the eight-panel version. Every joint on a real bridge needs a gusset plate and bolts, so fewer joints also means less connection hardware and a simpler build. The member-only comparison actually understates how much better six panels is.

## Final design and engineering recommendations

**Final design:** a six-panel Pratt truss in 6061-T6 aluminum, 12.0 m long and 2.0 m deep, with one truss on each side of a 2.0 m deck.

| Member group | Tube size |
|---|---|
| Top chord | 2.000" OD × 0.125" wall |
| End posts | 2.500" OD × 0.125" wall |
| Bottom chord | 1.000" OD × 0.065" wall |
| Verticals | 1.250" OD × 0.065" wall |
| Diagonals | 1.250" OD × 0.065" wall |

**Performance:** 65.2 kg total, η<sub>min</sub> = 2.02, δ<sub>mid</sub> = 14.8 mm.

**Recommendations before building:**

1. **Partial-span loading.** This design meets the specified uniform load. A follow-up check should look at partial-span loading, such as a crowd entering from one end, since the center diagonals could see compression under that case.
2. **Out-of-plane buckling of the top chord.** My analysis is two-dimensional. A 2.0 m deep truss is too short for overhead cross-bracing (there isn't enough headroom), so the top chord would need to be held sideways by stiff floor beams rigidly connected to the verticals at every panel point.
3. **Connections.** Welding reduces the strength of 6061-T6 near the weld, so bolted gusset plates are the better choice. They're also closer to the pin-joint assumption. Expect connections to add roughly 10 to 15% to the truss mass.
4. **Top chord margin.** At η = 2.02, the top chord is right at the requirement. Going up one tube size on just the top chord would add a few kilograms and a lot of margin.
5. **Vibration.** A bridge this light could feel bouncy underfoot. Its natural frequency should be checked against typical walking pace.

## Method and code

I did the analysis in a short Python script, using NumPy for the linear algebra and Matplotlib for the figures. It sets up the method-of-joints equations, solves for member forces and reactions, runs the unit-load deflection, checks every member against yield, buckling and slenderness, and repeats the self-weight loop until the sizes stop changing. The iteration study reruns the same procedure for each variation. Source: [truss_analysis.py]({{ "/assets/code/truss_analysis.py" | relative_url }}).


## AI disclosure

I used Claude Opus 5.5 to double check my hand calcs, proofread my python script, and generate nice images from my rough sketches.
