# ODD description — your Session 2 tumour model

Fill in each section. Keep it to one page. This is the standard way ABMs are
described in papers (Grimm et al. 2006, 2010, 2020) — you are practising a real
scientific skill, not busywork.

## 1. Overview

### 1.1 Purpose and patterns
*What question is this model for? (One sentence — e.g. "to show how tumour size
emerges from cell division and death without a rule setting a maximum size.")*

> 

*Which patterns should the model reproduce? These are what you will test it
against (ODD 2020; Session 3 builds on this). E.g. "growth slows as the tumour
gets bigger, without a size limit in the rules."*

- Pattern 1: 

### 1.2 Entities, state variables, and scales
*What are the agents? What does each one know about itself (state variables)? What
does one patch represent, and what does one tick represent?*

- **Agents:** 
- **State variables:** 
- **Spatial scale (a patch =):** 
- **Temporal scale (a tick =):** 

### 1.3 Process overview and scheduling
*What happens each tick, and in what order? (Describe the `go` procedure and the
three rules.)*

> 

## 2. Design concepts

- **Emergence:** *What pattern emerges that you did NOT program directly?*
  > 
- **Stochasticity:** *Where is randomness used, and why?*
  > 
- **Interaction:** *How do cells affect each other? (Hint: competition for space.)*
  > 
- **Observation:** *What do you measure/plot to see the model's behaviour?*
  > 

## 3. Details

- **Initialisation:** *What is the starting state? (How many cells, where, what age?)*
  > 
- **Input data:** *Does the model read any external data? (For this model: none.)*
  > 
- **Submodels:** *State each rule precisely, with its parameter.*
  - Death rule: 
  - Division rule (incl. the empty-neighbour condition): 
