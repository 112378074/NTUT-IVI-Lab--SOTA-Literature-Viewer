"""Conservative title/abstract tagging. A method tag is never performance evidence."""
import re
import unicodedata

TERMS = (
    'defect image synthesis', 'anomaly image generation', 'defect image generation',
    'synthetic anomalies', 'anomaly synthesis', 'anomaly generation', 'synthetic defects',
    'defect synthesis', 'pseudo anomalies', 'synthetic lesions', 'tumor synthesis',
    'lesion generation', 'lesion synthesis', 'lesion insertion', 'synthetic tumors',
    'feature level anomaly synthesis', 'feature perturbation for anomaly detection'
)
OUT = re.compile(r'\b(?:crystal|point defects?|oxygen vacanc\w*|superconductor\w*|photocatal\w*|'
                 r'lattice|software|molecular dynamics|electrocatal\w*|catalysts?|electrodes?|'
                 r'ion irradiation|adversarial attack|video surveillanc\w*|network intrusion|'
                 r'wireless|system logs?|financial|drug discovery|hyperspectral anomaly|time series|'
                 r'video anomal\w*|trajectory drift|explosives|nanocrystal\w*|electrochemical|nanostructures?|'
                 r'geophysical|earthquakes?|satellite telemetry|magnetic resonance spectroscopy|'
                 r'cosmolog\w*|wafer fabrication process|corrosion resistance|implant materials)\b')
TARGET = re.compile(r'\b(?:industrial|inspection|manufactur\w*|mvtec\w*|visa dataset|real iad|'
                    r'btad|kolektorsdd|surface defects?|defect(?:ive)? images?|defect detection|'
                    r'defect inspection|visual anomal\w*|image anomal\w*|anomalous images?|'
                    r'surface anomal\w*|medical|clinic\w*|tumou?rs?|lesions?|patholog\w*|'
                    r'brain|lung|liver|endoscop\w*|polyp\w*|x ray|mri|ct scans?|retinal|'
                    r'radiolog\w*|histopatholog\w*|organ segmentation|images? of products?)\b')
VIS = re.compile(r'\b(?:imag\w*|industrial|visual|inspection|mvtec\w*|visa dataset|medical|'
                 r'mri|ct|tomography|ultrasound|radiograph\w*|segmentation|endoscop\w*|'
                 r'pixel\w*|textures?|x ray|surface defect detection|inpainting|vision)\b')
SYN = re.compile(
    r'\b(?:anomal(?:y|ous)|defect(?:ive)?|lesion|tumou?r|polyp|patholog(?:y|ical))'
    r'(?: (?:image|sample|data|feature|mask|region|patch|appearance|volume)s?)? '
    r'(?:synthesis|generation|insertion|inpainting|simulation|synthesi[sz]er|generator)s?\b|'
    r'\b(?:synthesi[sz](?:ing|ed|es)|generating|generates?|generation of|simulation of|synthesis of|'
    r'implanting|inserting|simulating|synthetic|simulated|pseudo|artificial) (?:\w+ ){0,3}'
    r'(?:anomalies|anomaly|defects?|lesions?|tumou?rs?|polyps?|anomalous (?:images?|samples?|features?)|'
    r'defective (?:images?|samples?))\b(?! (?:heat ?maps?|scores?|maps?|predictions?|labels?|detectors?)\b)')
def flat(s):
    return re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',s or '').casefold()).strip()

def routes(title, abstract=''):
    t=flat(title)
    ctx=t+' '+flat(abstract)
    if OUT.search(t) or not TARGET.search(ctx) or not VIS.search(ctx):
        return []
    if re.search(r'\b(?:survey|review|bibliometric|taxonomy|retraction|corrigendum)\b',t):
        return []
    explicit=SYN.search(t)
    if not explicit and not (re.search(r'\b(?:anomal\w*|defects?|lesion\w*|tumou?rs?|polyp\w*|industrial inspection)\b',t)
                             and (SYN.search(ctx) or re.search(r'\b(?:cutpaste|perlin noise|synthetic images? for (?:rare )?\w* ?defect)\b',ctx))):
        return []
    # A purely physical defect in a material or a chemically induced lesion is not a synthetic example.
    if re.search(r'\b(?:ablation|radiofrequency|tissue damage|ion implantation|in vivo|catalytic|crystallin\w*)\b',t) and not re.search(r'\b(?:images?|deep learning|gan|diffusion model)\b',t):
        return []
    methods=[]
    for k,pat in [
        ('paste',r'cut ?paste|copy ?paste|self paste|perlin noise|poisson (?:image )?blending|patch pasting|draem|hand crafted'),
        ('feature',r'feature (?:level |space )?(?:perturbations?|synthesis|anomaly generation|anomaly synthesis)|perturbing (?:normal )?features|gradient ascent|synthetic anomalous features|pseudo anomalous features'),
        ('gan',r'(?!organs?\b)\w*gan(?:s)?|generative adversarial (?:network|model)s?'),
        ('diffusion',r'diffusion(?! weighted| tensor| mri| imaging)|ddpm|ddim|latent diffusion|stable diffusion|anomalydiffusion')]:
        if re.search(r'\b(?:'+pat+r')\b',ctx):methods.append(k)
    return methods or ['other']
