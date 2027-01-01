"""Halewood auto-poster: posts each new item to every connected network of its brand.

Sources of posts
  1. assets/social/auto/latest.json  -> the Windrova clip the social workflow just built
  2. tools/autopost/queue/<brand>/*.json -> hand-made posts, posted once their "when" (UTC ISO) has passed
     {"when": "2027-01-03T08:00:00Z", "title": "...", "video": "https://...mp4" | "image": "https://...jpg",
      "text": "default caption", "facebook": "...", "instagram": "...", "youtube": "...", "linkedin": "..."}

A network is used only when its keys exist (GitHub secrets, see brands.json). Missing keys = skipped, never an error.
State lives in tools/autopost/posted.json so nothing is ever posted twice.
"""
import json, os, sys, time, glob, datetime, pathlib, tempfile
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / 'tools' / 'autopost'
STATE = HERE / 'posted.json'
G = 'https://graph.facebook.com/' + os.environ.get('GRAPH_VER', 'v23.0')
TEST = os.environ.get('TEST') == '1'


def env(name):
    return os.environ.get(name, '').strip()


def log(*a):
    print(*a, flush=True)


def caption(item, net):
    return item.get(net) or item.get('text') or item.get('instagram') or item.get('title', '')


# ---------------- Facebook Page ----------------
def facebook(item, k):
    page, tok = env(k['page_id']), env(k['page_token'])
    if not (page and tok): return None
    msg = caption(item, 'facebook')
    if item.get('video'):
        r = requests.post(f'{G}/{page}/videos', data={'file_url': item['video'], 'description': msg, 'access_token': tok}, timeout=300)
    elif item.get('image'):
        r = requests.post(f'{G}/{page}/photos', data={'url': item['image'], 'caption': msg, 'access_token': tok}, timeout=120)
    else:
        r = requests.post(f'{G}/{page}/feed', data={'message': msg, 'access_token': tok}, timeout=60)
    r.raise_for_status(); return r.json().get('id') or r.json().get('post_id')


# ---------------- Instagram (business account linked to the Page) ----------------
def instagram(item, k):
    ig, tok = env(k['ig_user_id']), env(k['page_token'])
    if not (ig and tok) or not (item.get('video') or item.get('image')): return None
    data = {'caption': caption(item, 'instagram'), 'access_token': tok}
    if item.get('video'): data.update(media_type='REELS', video_url=item['video'], share_to_feed='true')
    else: data['image_url'] = item['image']
    r = requests.post(f'{G}/{ig}/media', data=data, timeout=120); r.raise_for_status(); cid = r.json()['id']
    for _ in range(60):  # wait until Instagram has processed the video (max ~10 min)
        s = requests.get(f'{G}/{cid}', params={'fields': 'status_code', 'access_token': tok}, timeout=60).json().get('status_code')
        if s == 'FINISHED': break
        if s == 'ERROR': raise RuntimeError('instagram processing error')
        time.sleep(10)
    r = requests.post(f'{G}/{ig}/media_publish', data={'creation_id': cid, 'access_token': tok}, timeout=120); r.raise_for_status()
    return r.json()['id']


# ---------------- YouTube (Shorts) ----------------
def youtube(item, k):
    cid, sec, ref = env('YT_CLIENT_ID'), env('YT_CLIENT_SECRET'), env(k['refresh_token'])
    if not (cid and sec and ref and item.get('video')): return None
    t = requests.post('https://oauth2.googleapis.com/token', data={'client_id': cid, 'client_secret': sec, 'refresh_token': ref, 'grant_type': 'refresh_token'}, timeout=60)
    t.raise_for_status(); at = t.json()['access_token']
    vid = requests.get(item['video'], timeout=300); vid.raise_for_status()
    desc = caption(item, 'youtube')
    title = (item.get('yt_title') or item.get('title') or desc.split('\n')[0])[:90]
    if '#shorts' not in title.lower(): title = (title[:89 - 8] + ' #Shorts')
    meta = {'snippet': {'title': title, 'description': desc, 'categoryId': '25' if k.get('news') else '22', 'tags': item.get('tags', [])},
            'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False}}
    init = requests.post('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
                         headers={'Authorization': 'Bearer ' + at, 'Content-Type': 'application/json; charset=UTF-8',
                                  'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(len(vid.content))},
                         data=json.dumps(meta), timeout=60)
    init.raise_for_status()
    up = requests.put(init.headers['Location'], headers={'Authorization': 'Bearer ' + at, 'Content-Type': 'video/mp4'}, data=vid.content, timeout=600)
    up.raise_for_status(); return up.json()['id']


# ---------------- LinkedIn (personal profile or company page) ----------------
def linkedin(item, k):
    tok, author = env(k['token']), env(k['author'])
    if not (tok and author): return None
    h = {'Authorization': 'Bearer ' + tok, 'LinkedIn-Version': os.environ.get('LI_VER', '202511'), 'X-Restli-Protocol-Version': '2.0.0', 'Content-Type': 'application/json'}
    post = {'author': author, 'commentary': caption(item, 'linkedin').replace('(', '\\(').replace(')', '\\)'), 'visibility': 'PUBLIC',
            'distribution': {'feedDistribution': 'MAIN_FEED', 'targetEntities': [], 'thirdPartyDistributionChannels': []},
            'lifecycleState': 'PUBLISHED', 'isReshareDisabledByAuthor': False}
    media = item.get('image') or item.get('video')
    if media:
        kind = 'images' if item.get('image') else 'videos'
        body = requests.get(media, timeout=300); body.raise_for_status()
        if kind == 'images':
            r = requests.post('https://api.linkedin.com/rest/images?action=initializeUpload', headers=h, json={'initializeUploadRequest': {'owner': author}}, timeout=60); r.raise_for_status()
            v = r.json()['value']; requests.put(v['uploadUrl'], data=body.content, headers={'Authorization': 'Bearer ' + tok}, timeout=300).raise_for_status(); urn = v['image']
        else:
            r = requests.post('https://api.linkedin.com/rest/videos?action=initializeUpload', headers=h,
                              json={'initializeUploadRequest': {'owner': author, 'fileSizeBytes': len(body.content), 'uploadCaptions': False, 'uploadThumbnail': False}}, timeout=60); r.raise_for_status()
            v = r.json()['value']; etags = []
            for ins in v['uploadInstructions']:
                part = body.content[ins['firstByte']:ins['lastByte'] + 1]
                u = requests.put(ins['uploadUrl'], data=part, headers={'Content-Type': 'application/octet-stream'}, timeout=300); u.raise_for_status(); etags.append(u.headers.get('etag', '').strip('"'))
            requests.post('https://api.linkedin.com/rest/videos?action=finalizeUpload', headers=h,
                          json={'finalizeUploadRequest': {'video': v['video'], 'uploadToken': v.get('uploadToken', ''), 'uploadedPartIds': etags}}, timeout=60).raise_for_status()
            urn = v['video']
            for _ in range(30):
                st = requests.get('https://api.linkedin.com/rest/videos/' + requests.utils.quote(urn, safe=''), headers=h, timeout=60).json().get('status')
                if st == 'AVAILABLE': break
                time.sleep(10)
        post['content'] = {'media': {'id': urn, 'title': item.get('title', '')[:200]}}
    r = requests.post('https://api.linkedin.com/rest/posts', headers=h, json=post, timeout=60); r.raise_for_status()
    return r.headers.get('x-restli-id', 'ok')


NETS = {'facebook': facebook, 'instagram': instagram, 'youtube': youtube, 'linkedin': linkedin}


def items():
    out = []
    latest = ROOT / 'assets/social/auto/latest.json'
    if latest.exists():
        it = json.loads(latest.read_text()); it['brand'] = 'windrova'; it['id'] = 'windrova-auto-' + it.get('created', '')
        it.setdefault('youtube', it.get('tiktok') or it.get('instagram')); it.setdefault('linkedin', it.get('facebook'))
        created = datetime.datetime.fromisoformat(it.get('created', '2000-01-01T00:00:00+00:00'))
        if datetime.datetime.now(datetime.timezone.utc) - created < datetime.timedelta(hours=6): out.append(it)
    now = datetime.datetime.now(datetime.timezone.utc)
    for f in sorted(glob.glob(str(HERE / 'queue' / '*' / '*.json'))):
        it = json.loads(open(f).read()); it['brand'] = pathlib.Path(f).parent.name; it['id'] = 'queue-' + it['brand'] + '-' + pathlib.Path(f).stem
        when = datetime.datetime.fromisoformat(it.get('when', '2000-01-01T00:00:00+00:00').replace('Z', '+00:00'))
        if when <= now and now - when < datetime.timedelta(hours=24): out.append(it)  # never dump a backlog
    return out


def main():
    brands = json.loads((HERE / 'brands.json').read_text())
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    changed = False
    for it in items():
        b = brands.get(it['brand'])
        if not b: log('no brand config for', it['brand']); continue
        done = state.setdefault(it['id'], {})
        for net, keys in b.items():
            if net not in NETS or done.get(net): continue
            try:
                if TEST: log('[test]', it['id'], net); continue
                res = NETS[net](it, keys)
                if res is None: continue  # keys not set up yet
                done[net] = str(res); changed = True; log('posted', it['id'], net, res)
            except Exception as e:
                msg = getattr(getattr(e, 'response', None), 'text', '') or str(e)
                done[net + '_error'] = msg[:300]; changed = True; log('FAILED', it['id'], net, msg[:300])
                if done.get(net + '_tries', 0) >= 2: done[net] = 'gave-up'
                done[net + '_tries'] = done.get(net + '_tries', 0) + 1
    if changed and not TEST:
        keep = dict(list(state.items())[-300:])
        STATE.write_text(json.dumps(keep, indent=1, ensure_ascii=False))
    log('done')


if __name__ == '__main__':
    main()
