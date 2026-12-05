> Made with AI tools (GitHub Copilot and Claude). I choose the settings, test the results, and make the decisions.

# HeartCheck

A simple tool that looks at ECG (heart signal) data and flags irregular heartbeats.

## Why I'm building this
Irregular heart rhythms are common, often go unnoticed, and can lead to serious problems like stroke. I want to see how far a simple, low-cost tool can go, one that anyone can use for a quick check or to learn how heart rhythms work.

## How it works
1. Loads ECG recordings from the MIT-BIH Arrhythmia Database (PhysioNet)
2. Finds each heartbeat
3. Measures the gaps between beats
4. Flags gaps that are far from the person's own normal (their median gap)

For example, a premature beat shows up as a short gap followed by a longer pause.

## Where it stands
- Beat finder working
- First detector working on record 100: it flags a premature beat using a 5% cutoff from the median gap
- Next: test on the full 30-minute recordings and check the results against the cardiologist labels

## Plans
- Check accuracy against cardiologist annotations (caught vs. false alarms)
- Test on more patients and a second dataset
- Try a simple machine learning model and compare it to the rule-based version
- Build a simple web page where you can upload a recording, with plain-language explanations of each flagged beat

## Disclaimer
This is a learning and research project. It is not a medical device and should not be used to diagnose anything. If you have concerns about your heart, talk to a doctor.
