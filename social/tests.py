from django.test import TestCase
class T(TestCase):
    def test_flow(self):
        c=self.client; j="application/json"
        def p(u,d={}): return c.post(u,d,content_type=j)
        a=p("/api/register/",{"username":"a","password":"Zx9!kLmq22"}); self.assertEqual(a.status_code,201)
        self.assertEqual(p("/api/posts/",{"content":"hi"}).status_code,201)
        pid=c.get("/api/posts/").json()["posts"][0]["id"]
        p("/api/logout/"); p("/api/register/",{"username":"b","password":"Zx9!kLmq22"})
        self.assertEqual(p(f"/api/posts/{pid}/comments/",{"text":"ok"}).status_code,201)
        p(f"/api/posts/{pid}/like/")
        x=c.get("/api/posts/").json()["posts"][0]; self.assertEqual(x["likes"],1)
        p(f"/api/users/{x['author_id']}/follow/")
        self.assertEqual(c.get(f"/api/users/{x['author_id']}/").json()["followers"],1)
        self.assertEqual(c.get("/").status_code,200)
