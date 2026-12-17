import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock,patch
from src import server
from src.scraper import WeixinScraper

FIXTURE='---\ntitle: Synthetic article\nauthor: Fixture author\npublish_time: 2026-01-01\n---\n\n# Test fixture\n\nPublic synthetic text only.'

class ReaderTests(unittest.IsolatedAsyncioTestCase):
 async def test_url_boundary_rejects_alternate_hosts_schemes_credentials_and_ports(self):
  with patch.object(server.scraper,'fetch_article',new_callable=AsyncMock) as fetch:
   for url in ['http://mp.weixin.qq.com/s/fixture','https://mp.weixin.qq.com.example.invalid/s/fixture','https://example.invalid/s/fixture','https://mp.weixin.qq.com/other','https://u:p@mp.weixin.qq.com/s/fixture','https://mp.weixin.qq.com:444/s/fixture','https://mp.weixin.qq.com:invalid/s/fixture']:
    with self.subTest(url=url):self.assertFalse((await server.read_weixin_article(url))['success'])
   fetch.assert_not_awaited()
 async def test_valid_legacy_and_short_article_paths_reach_extractor_with_fixture_only(self):
  value=WeixinScraper._parse_markdown(FIXTURE)
  with patch.object(server.scraper,'fetch_article',new_callable=AsyncMock,return_value=value) as fetch:
   for url in ['https://mp.weixin.qq.com/s/fixture','https://mp.weixin.qq.com/s?__biz=synthetic&mid=1']:
    self.assertEqual((await server.read_weixin_article(url))['title'],'Synthetic article')
   self.assertEqual(fetch.await_count,2)
 def test_structured_markdown_preserves_body(self):
  value=WeixinScraper._parse_markdown(FIXTURE);self.assertTrue(value['success']);self.assertEqual(value['author'],'Fixture author');self.assertIn('# Test fixture',value['content'])
 def test_windows_line_endings_preserve_metadata(self):
  self.assertEqual(WeixinScraper._parse_markdown(FIXTURE.replace('\n','\r\n'))['title'],'Synthetic article')
 def test_plain_markdown_is_usable_without_frontmatter(self):
  self.assertEqual(WeixinScraper._parse_markdown('## Plain fixture')['content'],'## Plain fixture')
 def test_unclosed_frontmatter_fails_clearly(self):
  self.assertFalse(WeixinScraper._parse_markdown('---\ntitle: fixture')['success'])
 def test_non_mapping_frontmatter_fails_clearly(self):
  self.assertFalse(WeixinScraper._parse_markdown('---\n- one\n- two\n---\nbody')['success'])
 def test_yaml_object_constructor_is_not_executed(self):
  self.assertFalse(WeixinScraper._parse_markdown('---\ntitle: !!python/object:unsafe {}\n---\nbody')['success'])
 async def test_missing_external_cli_is_actionable(self):
  with patch('src.scraper.shutil.which',return_value=None):
   result=await WeixinScraper().fetch_article('https://mp.weixin.qq.com/s/fixture');self.assertFalse(result['success']);self.assertIn('not found',result['error'])
 async def test_subprocess_failure_preserves_access_boundaries(self):
  proc=SimpleNamespace(returncode=13,communicate=AsyncMock(return_value=(b'',b'Fixture authentication boundary')))
  with patch('src.scraper.shutil.which',return_value='synthetic-cli'),patch('src.scraper.asyncio.create_subprocess_exec',new_callable=AsyncMock,return_value=proc):
   result=await WeixinScraper().fetch_article('https://mp.weixin.qq.com/s/fixture');self.assertFalse(result['success']);self.assertIn('auth required',result['error'])
 async def test_subprocess_timeout_kills_and_reaps_child(self):
  proc=SimpleNamespace(returncode=None,communicate=AsyncMock(),kill=unittest.mock.Mock(),wait=AsyncMock())
  async def timed_out(awaitable,**kwargs):
   awaitable.close()
   raise asyncio.TimeoutError
  with patch('src.scraper.shutil.which',return_value='synthetic-cli'),patch('src.scraper.asyncio.create_subprocess_exec',new_callable=AsyncMock,return_value=proc),patch('src.scraper.asyncio.wait_for',side_effect=timed_out):
   result=await WeixinScraper().fetch_article('https://mp.weixin.qq.com/s/fixture');self.assertFalse(result['success']);proc.kill.assert_called_once();proc.wait.assert_awaited_once()
 def test_known_external_cli_failures_have_explicit_messages(self):
  for code,meaning in [(10,'network error'),(11,'anti-bot'),(12,'paywalled'),(20,'parse/extract')]:self.assertIn(meaning,WeixinScraper._explain_exit_code(code,b''))

if __name__=='__main__':unittest.main()
