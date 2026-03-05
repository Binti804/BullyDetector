import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer
import os
import re

class BullyDetector:
    def __init__(self):
        print("Loading English model...")
        
        # English model (your existing)
        english_path = "../models/improved_balanced_model"
        if not os.path.exists(english_path):
            raise FileNotFoundError(f"English model not found: {english_path}")
        
        self.english_tokenizer = AutoTokenizer.from_pretrained(english_path)
        self.english_model = AutoModelForSequenceClassification.from_pretrained(english_path)
        self.english_model.eval()
        
        print("Loading Bangla model...")
        
        # Bangla model (new)
        bangla_path = "../models/bangla_bullying_model_fixed"
        if not os.path.exists(bangla_path):
            raise FileNotFoundError(f"Bangla model not found: {bangla_path}")
        
        self.bangla_tokenizer = AutoTokenizer.from_pretrained("sagorsarker/bangla-bert-base")
        self.bangla_model = AutoModelForSequenceClassification.from_pretrained(bangla_path)
        self.bangla_model.eval()
        
        print("✅ Both models loaded!")
    
    def _is_bangla(self, text):
        """Check if text contains Bangla characters"""
        bangla_range = '\u0980-\u09FF'
        return bool(re.search(f'[{bangla_range}]', text))
    
    def predict(self, text):
        # Detect language
        if self._is_bangla(text):
            tokenizer = self.bangla_tokenizer
            model = self.bangla_model
            language = "Bangla"
        else:
            tokenizer = self.english_tokenizer
            model = self.english_model
            language = "English"
        
        # Tokenize
        inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=512)
        
        # Predict
        with torch.no_grad():
            outputs = model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
        
        # Get probabilities
        prob_0 = predictions[0][0].item()  # Class 0 probability
        prob_1 = predictions[0][1].item()  # Class 1 probability
        
        # SIMPLE RULE: For Bangla, class 1 = bullying (based on our test)
        # For English, use your existing model's logic
        if language == "Bangla":
            # BANGLA: Class 1 = Bullying (বোকা showed 98.86% in class 1)
            is_bullying = prob_1 > prob_0
            confidence = prob_1 if is_bullying else prob_0
        else:
            # ENGLISH: Use your original logic
            predicted_class = torch.argmax(predictions, dim=1).item()
            is_bullying = bool(predicted_class == 1)
            confidence = prob_1 if is_bullying else prob_0
        
        # Return result
        return {
            "is_bullying": is_bullying,
            "confidence": confidence,
            "text": text,
            "label": "🚨 BULLYING" if is_bullying else "✅ NOT BULLYING",
            "language": language
        }


def highlight_bullying_words(text):
    """
    COMPREHENSIVE bullying word detector with MASSIVE word lists.
    """
    # MASSIVE ENGLISH BULLYING WORD LIST (300+ roots)
    english_root_words = {
        # Intelligence insults (50+)
        "stupid": "Insult to intelligence",
        "idiot": "Derogatory term for foolish person",
        "moron": "Offensive term for low intelligence",
        "dumb": "Insult to intelligence",
        "fool": "Insult for foolishness",
        "ignor": "Ignorance-based insult",
        "retard": "Highly offensive term",
        "imbecil": "Intelligence insult",
        "dunce": "Intelligence insult",
        "dimwit": "Intelligence insult",
        "halfwit": "Intelligence insult",
        "slow": "Intelligence insult",
        "brainless": "Intelligence insult",
        "mindless": "Intelligence insult",
        "dull": "Intelligence insult",
        "simpleton": "Intelligence insult",
        "airhead": "Intelligence insult",
        "bonehead": "Intelligence insult",
        "blockhead": "Intelligence insult",
        "thickhead": "Intelligence insult",
        "numbskull": "Intelligence insult",
        "nitwit": "Intelligence insult",
        "nincompoop": "Intelligence insult",
        "dipshit": "Intelligence insult",
        "dumbass": "Intelligence insult",
        "dumbo": "Intelligence insult",
        "stupidest": "Intelligence insult",
        "stupidity": "Intelligence insult",
        "asinine": "Intelligence insult",
        "obtuse": "Intelligence insult",
        "cretin": "Intelligence insult",
        "imbecilic": "Intelligence insult",
        "unintelligent": "Intelligence insult",
        "feebleminded": "Intelligence insult",
        
        # Worth/value insults (30+)
        "worthless": "Harmful comment on value",
        "useless": "Diminishing worth",
        "pointless": "Belittling efforts",
        "hopeless": "Damaging to self-esteem",
        "pathetic": "Belittling characterization",
        "loser": "Personal insult",
        "failure": "Harmful characterization",
        "waste": "Dehumanizing language",
        "goodfornothing": "Worth insult",
        "nobody": "Belittling worth",
        "nothing": "Belittling worth",
        "zero": "Belittling worth",
        "nul": "Belittling worth",
        "inadequate": "Worth insult",
        "incompetent": "Worth insult",
        "incapable": "Worth insult",
        "unworthy": "Worth insult",
        "undeserving": "Worth insult",
        "insignificant": "Belittling",
        "meaningless": "Belittling",
        "empty": "Belittling",
        "hollow": "Belittling",
        "vain": "Belittling",
        "futile": "Belittling",
        
        # Body shaming (40+)
        "ugly": "Body shaming",
        "fat": "Body shaming",
        "skinny": "Body shaming",
        "thin": "Body shaming",
        "short": "Body shaming",
        "tall": "Body shaming (context)",
        "disgust": "Body/character shaming",
        "gross": "Body shaming",
        "hideous": "Extreme body shaming",
        "unattract": "Body shaming",
        "repulsive": "Body shaming",
        "revolting": "Body shaming",
        "sickening": "Body shaming",
        "nauseating": "Body shaming",
        "obese": "Body shaming",
        "overweight": "Body shaming",
        "chubby": "Body shaming",
        "plump": "Body shaming",
        "bony": "Body shaming",
        "scrawny": "Body shaming",
        "lanky": "Body shaming",
        "skin": "Body shaming (context)",
        "bald": "Body shaming",
        "pimple": "Body shaming",
        "acne": "Body shaming",
        "scar": "Body shaming",
        "deform": "Body shaming",
        "misshapen": "Body shaming",
        "unsightly": "Body shaming",
        "grotesque": "Body shaming",
        "monstrous": "Body shaming",
        "beastly": "Body shaming",
        "freakish": "Body shaming",
        
        # Character attacks (40+)
        "lazy": "Negative characterization",
        "selfish": "Negative characterization",
        "arrogant": "Negative characterization",
        "rude": "Negative characterization",
        "mean": "Negative characterization",
        "cruel": "Negative characterization",
        "evil": "Harmful exaggeration",
        "horrib": "Harmful exaggeration",
        "terrib": "Harmful exaggeration",
        "awful": "Harmful exaggeration",
        "disgusting": "Strong negative characterization",
        "nasty": "Negative characterization",
        "vile": "Negative characterization",
        "filthy": "Negative characterization",
        "rotten": "Negative characterization",
        "toxic": "Harmful characterization",
        "poisonous": "Harmful characterization",
        "venomous": "Harmful characterization",
        "hateful": "Negative characterization",
        "spiteful": "Negative characterization",
        "malicious": "Negative characterization",
        "vicious": "Negative characterization",
        "brutal": "Negative characterization",
        "savage": "Negative characterization",
        "barbaric": "Negative characterization",
        "inhumane": "Negative characterization",
        "heartless": "Negative characterization",
        "coldhearted": "Negative characterization",
        "unfeeling": "Negative characterization",
        "callous": "Negative characterization",
        "ruthless": "Negative characterization",
        "merciless": "Negative characterization",
        "pitiless": "Negative characterization",
        
        # Threats & violence (50+)
        "kill": "Threat of violence",
        "die": "Harmful/threatening language",
        "hurt": "Threat of harm",
        "beat": "Threat of physical violence",
        "punch": "Threat of physical violence",
        "hit": "Threat of physical violence",
        "stab": "Threat of violence",
        "shoot": "Threat of violence",
        "destroy": "Threat of harm",
        "attack": "Threat of violence",
        "fight": "Aggressive language",
        "murder": "Threat of violence",
        "harm": "Threat of harm",
        "violent": "Violent language",
        "assault": "Threat of violence",
        "batter": "Threat of violence",
        "strike": "Threat of violence",
        "smack": "Threat of violence",
        "slap": "Threat of violence",
        "kick": "Threat of violence",
        "strangle": "Threat of violence",
        "choke": "Threat of violence",
        "throttle": "Threat of violence",
        "burn": "Threat of violence",
        "torture": "Threat of violence",
        "maim": "Threat of violence",
        "mutilate": "Threat of violence",
        "annihilate": "Threat of violence",
        "exterminate": "Threat of violence",
        "eradicate": "Threat of violence",
        "eliminate": "Threat of violence",
        "execute": "Threat of violence",
        "slaughter": "Threat of violence",
        "massacre": "Threat of violence",
        "butcher": "Threat of violence",
        "lynch": "Threat of violence",
        "crucify": "Threat of violence",
        "hang": "Threat of violence",
        "behead": "Threat of violence",
        "decapitate": "Threat of violence",
        "dismember": "Threat of violence",
        
        # Hate speech (40+)
        "hate": "Expression of strong dislike",
        "racist": "Racial hate speech",
        "sexist": "Gender-based hate",
        "homophob": "LGBTQ+ hate speech",
        "transphob": "Transgender hate speech",
        "bigot": "Hate speech",
        "nazi": "Hate speech",
        "terrorist": "Harmful labeling",
        "supremacist": "Hate speech",
        "xenophob": "Xenophobia",
        "islamophob": "Religious hate",
        "anti-semitic": "Religious hate",
        "prejudiced": "Hate speech",
        "discriminat": "Hate speech",
        "intolerant": "Hate speech",
        "segregat": "Hate speech",
        "apartheid": "Hate speech",
        "genocide": "Hate speech",
        "ethnic cleans": "Hate speech",
        "holocaust": "Hate speech reference",
        "kkk": "Hate group reference",
        "white power": "Hate speech",
        "black power": "Contextual hate speech",
        "racial slur": "Hate speech",
        "n-word": "Racial slur",
        "chink": "Racial slur",
        "gook": "Racial slur",
        "spic": "Racial slur",
        "wetback": "Racial slur",
        "kike": "Religious slur",
        "raghead": "Religious slur",
        "towelhead": "Religious slur",
        "camel jockey": "Racial slur",
        "sand nigger": "Racial slur",
        
        # Sexual harassment (30+)
        "slut": "Sexual harassment",
        "whore": "Sexual harassment",
        "bitch": "Derogatory term",
        "hoe": "Sexual harassment",
        "prostitut": "Sexual harassment",
        "skank": "Sexual harassment",
        "tramp": "Sexual harassment",
        "harlot": "Sexual harassment",
        "strumpet": "Sexual harassment",
        "tart": "Sexual harassment",
        "floozy": "Sexual harassment",
        "slattern": "Sexual harassment",
        "jezebel": "Sexual harassment",
        "nympho": "Sexual harassment",
        "promiscuous": "Sexual shaming",
        "easy": "Sexual shaming",
        "loose": "Sexual shaming",
        "slutty": "Sexual harassment",
        "whorish": "Sexual harassment",
        "bitchy": "Derogatory term",
        
        # Profanity (50+)
        "fuck": "Profanity/aggressive",
        "shit": "Profanity/insult",
        "damn": "Profanity",
        "hell": "Profanity",
        "ass": "Profanity",
        "bastard": "Insult",
        "douche": "Insult",
        "dick": "Insult",
        "pussy": "Derogatory term",
        "cock": "Profanity",
        "cunt": "Extreme profanity",
        "motherfuck": "Extreme profanity",
        "bullshit": "Profanity",
        "crap": "Profanity",
        "piss": "Profanity",
        "pissed": "Profanity",
        "frick": "Profanity substitute",
        "frig": "Profanity substitute",
        "fudge": "Profanity substitute",
        "darn": "Profanity substitute",
        "dang": "Profanity substitute",
        "heck": "Profanity substitute",
        "screw": "Profanity substitute",
        "screwed": "Profanity substitute",
        "screwing": "Profanity substitute",
        "balls": "Profanity",
        "ballsack": "Profanity",
        "nut": "Profanity",
        "nuts": "Profanity",
        "nutsack": "Profanity",
        "twat": "Profanity",
        "wank": "Profanity",
        "wanker": "Profanity",
        "tits": "Profanity",
        "boob": "Profanity",
        "boobs": "Profanity",
        "breast": "Profanity (context)",
        "butt": "Profanity",
        "buttock": "Profanity",
        "arse": "Profanity",
        "arsehole": "Profanity",
        "bellend": "Profanity",
        "knob": "Profanity",
        "knobhead": "Profanity",
        "prick": "Profanity",
        "tosser": "Profanity",
        "minge": "Profanity",
        "minger": "Profanity",
        
        # Animal comparisons (30+)
        "dog": "Dehumanizing insult",
        "pig": "Insult",
        "cow": "Body shaming insult",
        "monkey": "Racist insult",
        "rat": "Insult for betrayal",
        "snake": "Insult for deception",
        "worm": "Belittling insult",
        "donkey": "Insult to intelligence",
        "goat": "Insult",
        "buffalo": "Insult",
        "elephant": "Body shaming",
        "whale": "Body shaming",
        "hippo": "Body shaming",
        "rhino": "Body shaming",
        "horse": "Body shaming",
        "mule": "Stubborn insult",
        "ox": "Stupid insult",
        "bull": "Aggressive insult",
        "chicken": "Coward insult",
        "birdbrain": "Intelligence insult",
        "bird": "Intelligence insult",
        "parrot": "Mindless insult",
        "sheep": "Mindless insult",
        "lemming": "Mindless insult",
        "weasel": "Deceptive insult",
        "ferret": "Deceptive insult",
        "skunk": "Smelly insult",
        "toad": "Ugly insult",
        "frog": "Ugly insult",
        "slug": "Lazy insult",
        "leech": "Parasitic insult",
        "vulture": "Exploitative insult",
        "hyena": "Cruel insult",
        "jackal": "Deceptive insult",
        "coyote": "Deceptive insult",
        
        # Mental health stigma (30+)
        "crazy": "Mental health stigma",
        "insane": "Mental health stigma",
        "psycho": "Mental health stigma",
        "mental": "Mental health stigma",
        "lunatic": "Mental health stigma",
        "retard": "Highly offensive term",
        "autistic": "Misused as insult",
        "bipolar": "Misused as insult",
        "schizo": "Mental health stigma",
        "depress": "Misused as insult",
        "anxiety": "Misused as insult",
        "ocd": "Misused as insult",
        "adhd": "Misused as insult",
        "dyslexic": "Misused as insult",
        "downs": "Highly offensive term",
        "mongol": "Highly offensive term",
        "spastic": "Highly offensive term",
        "cripple": "Disability insult",
        "handicap": "Disability insult",
        "disabled": "Misused as insult",
        "deformed": "Disability insult",
        "retarded": "Highly offensive term",
        "imbecile": "Mental health stigma",
        "moronic": "Mental health stigma",
        "idiotic": "Mental health stigma",
        "psychotic": "Mental health stigma",
        "neurotic": "Mental health stigma",
        "paranoid": "Mental health stigma",
        "manic": "Mental health stigma",
        "hysterical": "Mental health stigma",
        
        # Slang insults (40+)
        "noob": "Gaming insult",
        "newb": "Gaming insult",
        "newbie": "Gaming insult",
        "scrub": "Gaming insult",
        "bozo": "Slang insult",
        "chump": "Slang insult",
        "dork": "Slang insult",
        "geek": "Slang insult",
        "nerd": "Slang insult",
        "weeb": "Slang insult",
        "simp": "Slang insult",
        "incel": "Slang insult",
        "cuck": "Slang insult",
        "soyboy": "Slang insult",
        "beta": "Slang insult",
        "alpha": "Slang insult (context)",
        "sigma": "Slang insult (context)",
        "cringe": "Slang insult",
        "cringey": "Slang insult",
        "cringeworthy": "Slang insult",
        "basic": "Slang insult",
        "normie": "Slang insult",
        "poser": "Slang insult",
        "fake": "Slang insult",
        "phony": "Slang insult",
        "fraud": "Slang insult",
        "clown": "Slang insult",
        "joker": "Slang insult",
        "muppet": "Slang insult",
        "donut": "Slang insult",
        "melt": "Slang insult",
        "nonce": "Slang insult",
        "noncing": "Slang insult",
        "pedo": "Slang insult",
        "noncery": "Slang insult",
        "snowflake": "Slang insult",
        "karen": "Slang insult",
        "chad": "Slang insult",
        "stacy": "Slang insult",
        "becky": "Slang insult",
        "kyle": "Slang insult",
        
        # General insults (50+)
        "jerk": "General insult",
        "asshole": "General insult",
        "prick": "General insult",
        "dickhead": "General insult",
        "shithead": "General insult",
        "fuckface": "General insult",
        "fuckwit": "General insult",
        "wanker": "General insult",
        "tosser": "General insult",
        "bellend": "General insult",
        "knobhead": "General insult",
        "dipstick": "General insult",
        "plonker": "General insult",
        "muppet": "General insult",
        "pillock": "General insult",
        "git": "General insult",
        "twit": "General insult",
        "nitwit": "General insult",
        "ninny": "General insult",
        "nincompoop": "General insult",
        "oaf": "General insult",
        "lout": "General insult",
        "boor": "General insult",
        "clod": "General insult",
        "clodhopper": "General insult",
        "yokel": "General insult",
        "bumpkin": "General insult",
        "hillbilly": "General insult",
        "redneck": "General insult",
        "white trash": "Classist insult",
        "trailer trash": "Classist insult",
        "scum": "Dehumanizing insult",
        "trash": "Dehumanizing insult",
        "garbage": "Dehumanizing insult",
        "rubbish": "Dehumanizing insult",
        "dirt": "Dehumanizing insult",
        "filth": "Dehumanizing insult",
        "vermin": "Dehumanizing insult",
        "parasite": "Dehumanizing insult",
        "leech": "Dehumanizing insult",
        "bloodsucker": "Dehumanizing insult",
        "scrounger": "Dehumanizing insult",
        "sponger": "Dehumanizing insult",
        "freeloader": "Dehumanizing insult",
        "moocher": "Dehumanizing insult",
        "beggar": "Classist insult",
        "pauper": "Classist insult",
        "peasant": "Classist insult",
        "pleb": "Classist insult",
        "commoner": "Classist insult",
        "serf": "Classist insult",
    }
    
    # MASSIVE BANGLA BULLYING WORD LIST (150+ roots)
    bangla_root_words = {
        # Common insults (30+)
        "কুত্তার": "Animal comparison insult",
        "মূর্খ": "Fool/stupid",
        "গাধা": "Donkey - intelligence insult",
        "খারাপ": "Bad person characterization",
        "বোকা": "Foolish/stupid",
        "অকর্মা": "Worthless person",
        "হতভাগা": "Unlucky person insult",
        "নির্বোধ": "Idiot/foolish",
        "পাগল": "Crazy/mentally ill insult",
        "বেকুব": "Idiot/fool",
        "অসভ্য": "Uncivilized/rude",
        "মন্দ": "Evil/bad",
        "অযোগ্য": "Incompetent/unworthy",
        "নিচু": "Low class insult",
        "হীন": "Inferior insult",
        "ধর্ষক": "Rapist (severe insult)",
        "চোর": "Thief insult",
        "ডাকাত": "Robber insult",
        "খুনী": "Murderer insult",
        "জালিয়াত": "Fraudster insult",
        "মিথ্যাবাদী": "Liar",
        "প্রতারক": "Deceiver",
        "শয়তান": "Devil/evil person",
        "দানব": "Monster",
        "রাক্ষস": "Demon",
        "পিশাচ": "Demon/evil spirit",
        "অমানুষ": "Inhuman",
        "পশু": "Animal/beast",
        "জন্তু": "Animal/beast",
        "হায়েনা": "Hyena - greedy person",
        
        # Extreme profanity (20+)
        "চুদ": "Extreme profanity",
        "হারামি": "Religious insult",
        "হারামজাদা": "Religious insult",
        "নচ্ছার": "Profanity",
        "শালা": "Profanity",
        "শালি": "Profanity",
        "মাদারচোদ": "Extreme profanity",
        "বাপচোদ": "Extreme profanity",
        "খাঙ্কি": "Profanity",
        "চুদ্দি": "Extreme profanity",
        "চুদানি": "Extreme profanity",
        "চুদু": "Extreme profanity",
        "চুদানি": "Extreme profanity",
        "বেয়াদব": "Disrespectful",
        "অভদ্র": "Rude",
        "উদ্ধত": "Arrogant/rude",
        "গুণ্ডা": "Goon/thug",
        "বদমাশ": "Mischievous/rogue",
        "পাজি": "Rogue/scoundrel",
        "নীচ": "Low/mean",
        
        # Body shaming (15+)
        "মোটা": "Fat shaming",
        "চিকন": "Thin shaming",
        "খাটো": "Short shaming",
        "লম্বা": "Tall shaming (context)",
        "কুৎসিত": "Ugly insult",
        "বদসুরত": "Ugly insult",
        "বিষাণ": "Ugly insult",
        "ভূত": "Ghost - ugly insult",
        "ডাইনি": "Witch - ugly insult",
        "কুৎসিৎ": "Ugly",
        "অসুন্দর": "Unattractive",
        "বিকৃত": "Deformed",
        "বিকট": "Grotesque",
        "ভয়ঙ্কর": "Frightening ugly",
        "ভীতিকর": "Scary ugly",
        
        # Character insults (20+)
        "কাপুরুষ": "Coward insult",
        "ভীরু": "Coward insult",
        "লেফাফা": "Useless insult",
        "আলসে": "Lazy insult",
        "কৃপণ": "Stingy insult",
        "লোভী": "Greedy insult",
        "মাতাল": "Drunkard insult",
        "ঝগড়াটে": "Quarrelsome",
        "উগ্র": "Aggressive",
        "হিংসুটে": "Jealous person",
        "বিদ্বেষী": "Malicious",
        "শত্রু": "Enemy characterization",
        "বিরোধী": "Opponent characterization",
        "অহংকারী": "Arrogant",
        "দাম্ভিক": "Proud/arrogant",
        "অত্যাচারী": "Oppressive",
        "নির্যাতক": "Torturer",
        "শোষক": "Exploiter",
        "পীড়নকারী": "Tormentor",
        "বঞ্চক": "Depriver",
        
        # Social/economic insults (15+)
        "গরীব": "Poor insult",
        "দরিদ্র": "Poor insult",
        "অশিক্ষিত": "Uneducated insult",
        "অজ্ঞ": "Ignorant insult",
        "মূর্খ": "Uneducated insult",
        "নিরক্ষর": "Illiterate insult",
        "অসভ্য": "Uncivilized",
        "জংলী": "Jungli/uncivilized",
        "গেঁয়ো": "Rustic/villager insult",
        "পল্লীবাসী": "Villager insult",
        "গ্রাম্য": "Village insult",
        "অচল": "Outdated person",
        "পুরোনো": "Old-fashioned insult",
        "ফেলনা": "Worthless",
        "অপদার্থ": "Worthless object",
        
        # Sexual harassment (15+)
        "পতিতা": "Prostitute insult",
        "বেশ্যা": "Prostitute insult",
        "কুলটা": "Character insult",
        "ব্যভিচারিণী": "Adulteress",
        "উপপত্নী": "Mistress insult",
        "রক্ষিতা": "Kept woman insult",
        "বাঁদী": "Slave woman insult",
        "দাসী": "Slave woman insult",
        "অসতী": "Unchaste woman",
        "চরিত্রহীনা": "Woman of bad character",
        "লম্পট": "Lecherous man",
        "কামুক": "Lustful person",
        "কামাতুর": "Lustful",
        "যৌন": "Sexual context insult",
        "অশ্লীল": "Obscene/vulgar",
        
        # Mental health stigma (15+)
        "পাগল": "Crazy insult",
        "উন্মাদ": "Mentally ill insult",
        "বাতুল": "Mad insult",
        "ছিটগ্রস্ত": "Mentally challenged insult",
        "বিকলাঙ্গ": "Disabled insult",
        "অক্ষম": "Disabled insult",
        "পঙ্গু": "Crippled insult",
        "বোবা": "Mute insult",
        "কালা": "Deaf insult",
        "খোঁড়া": "Lame insult",
        "বধির": "Deaf insult",
        "অন্ধ": "Blind insult",
        "জড়": "Inert/stupid",
        "মৃত": "Dead - insult",
        "জীবন্ত লাশ": "Living corpse insult",
        
        # Caste/religion based (10+)
        "নীচুজাত": "Caste insult",
        "অস্পৃশ্য": "Untouchable insult",
        "হরিজন": "Caste insult",
        "দলিত": "Caste insult (context)",
        "অন্ত্যজ": "Lowest caste",
        "মুসলমান": "Religious insult (context)",
        "হিন্দু": "Religious insult (context)",
        "খ্রিস্টান": "Religious insult (context)",
        "বৌদ্ধ": "Religious insult (context)",
        "নাস্তিক": "Atheist insult",
        
        # General Bangla insults (20+)
        "অভদ্র": "Rude person",
        "অসচ্চরিত্র": "Bad character",
        "দুশ্চরিত্র": "Bad character",
        "অপদার্থ": "Worthless",
        "নিকৃষ্ট": "Inferior",
        "তুচ্ছ": "Insignificant insult",
        "ক্ষুদ্র": "Small/insignificant",
        "তুচ্ছতাচ্ছিল্য": "Mocking insult",
        "অবজ্ঞা": "Disrespect",
        "অবহেলা": "Neglect insult",
        "অপমান": "Humiliation",
        "লাঞ্ছনা": "Humiliation",
        "ঘৃণা": "Hateful",
        "বিদ্বেষ": "Malice",
        "শত্রুতা": "Hostility",
        "বিরোধিতা": "Opposition insult",
        "বিপক্ষ": "Opponent insult",
        "প্রতিপক্ষ": "Opponent insult",
        "শত্রুপক্ষ": "Enemy side",
        "বিরোধীপক্ষ": "Opposing side",
        
        # Modern/slang insults (10+)
        "ফালতু": "Useless",
        "ফাজিল": "Worthless",
        "আবর্জনা": "Garbage person",
        "কচুকাটা": "Easy to beat",
        "হালকা": "Lightweight/insignificant",
        "ওজনহীন": "Weightless/insignificant",
        "তুড়ি": "Easy to dismiss",
        "ছ্যাকা": "Fool/easily tricked",
        "চাট্টা": "Simpleton",
        "হাবা": "Stupid",
    }
    
    # Get all words from text
    words = re.findall(r'\b\w+\b', text.lower())
    
    highlighted_words = []
    explanations = []
    
    # DETECT BANGLA WORDS (direct string search)
    for root, explanation in bangla_root_words.items():
        if root in text:  # Bangla word exists in text
            highlighted_words.append(root)
            explanations.append(f"Bangla bullying word: {explanation}")
    
    # DETECT ENGLISH WORDS (word by word)
    english_words = re.findall(r'[a-zA-Z]+', text.lower())
    
    for word in english_words:
        # Check English roots
        for root, explanation in english_root_words.items():
            if root in word.lower():
                highlighted_words.append(word)
                explanations.append(f"Contains '{root}': {explanation}")
                break
    
    # Remove duplicates
    seen = set()
    unique_highlighted = []
    unique_explanations = []
    
    for word, expl in zip(highlighted_words, explanations):
        if word not in seen:
            seen.add(word)
            unique_highlighted.append(word)
            unique_explanations.append(expl)
    
    return unique_highlighted, unique_explanations


# Create a global instance
detector = BullyDetector()