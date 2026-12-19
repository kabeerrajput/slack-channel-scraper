from Selenium_Utils import SeleniumUtils
import time
import json


class SlackScraper:
    def __init__(self, config_path="communities.json"):
        with open(config_path, encoding="utf-8") as f:
            self.communities = json.load(f)
        self._selenium = SeleniumUtils()
        self.navigate_to_slack()
        self.execute_process()
        self._selenium.driver.close()

    def execute_process(self):
        all_data = {}
        community_name = ""

        communities_urls = {name: item["url"] for name, item in self.communities.items()}

        for community_name, community_url in communities_urls.items():
            if community_name not in all_data:
                all_data[community_name] = {}

            for channel_id in self.community_groups_channel_id(community_name):
                print(f"Community Name: {community_name} -> {channel_id}")
                self.jump_to_jan_2025(channel_id, community_url + channel_id)
                messages_data = self.fetch_messages_by_scroll()

                all_data[community_name][channel_id] = messages_data
                print(f"✅ Collected {len(messages_data)} messages")

        with open(f"{community_name}_slack_messages.json", "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=4)

    def fetch_messages_by_scroll(self):
        messages_path = '//div[@class="p-rich_text_block"]'
        date_section_path = '//div[@class="c-virtual_list__sticky_container"]//button'
        chat_history_loading = '(//div[@class="p-degraded_list__loading"])[last()]'
        scroll_loading = '//div[@id="message-list_loadingSpinner"]'
        scroll_container_xpath = '(//div[@data-qa="slack_kit_scrollbar" and @class="c-scrollbar__hider"])[2]'
        scroll_element = self._selenium.get_element(scroll_container_xpath)
        replies_section_path = '//div[@class="p-rich_text_block"]/ancestor::div[contains(@class, "c-message_kit__blocks")]/following-sibling::div[@data-qa="reply_bar"]'
        replies_messages_path = '//div[@data-qa="threads_flexpane"]//div[@class="p-rich_text_block"]'
        replies_section_close_button = '//button[@aria-label="Close"]'
        replies_loading = '//div[@class="p-flexpane_loading"]'

        messages_data = []
        current_date = []
        replies_id = []
        last_message = None
        same_count = 0
        max_same = 5  # stop after 5 times with same last message

        while True:
            self._selenium.scroll_to_element(chat_history_loading)
            self._selenium.driver.execute_script("arguments[0].scrollBy(0, 5000);", scroll_element)
            self._selenium.wait_for_loading_to_finish(scroll_loading)
            time.sleep(1)

            section_date_list = [o for o in self._selenium.get_text_list(date_section_path) if o not in current_date]
            for date in section_date_list:
                print(f"Current date: {date}")

                self._selenium.wait_for_element_intractable(date_section_path + '[.="{0}"]'.format(date), 5)
                self._selenium.scroll_to_element(date_section_path + '[.="{0}"]'.format(date))
                time.sleep(0.5)

                self._selenium.wait_for_element_intractable(messages_path)
                messages_list = self._selenium.get_text_list(messages_path)
                messages_data.extend(messages_list)

                self._selenium.scroll_to_element(f'({messages_path})[{len(messages_list)}]')
                self._selenium.wait_for_loading_to_finish(scroll_loading)
                time.sleep(0.5)

                current_date.append(date)

                replies_messages = self._selenium.get_elements_list(replies_section_path)
                if replies_messages not in [False, []]:
                    for i in range(len(replies_messages)):
                        if replies_messages[i].id in replies_id:
                            print("Same reply box found.")
                            continue
                        self._selenium.scroll_to_element(f'({replies_section_path})[{i + 1}]')
                        time.sleep(0.5)
                        self._selenium.click_element(f'({replies_section_path})[{i + 1}]')
                        self._selenium.wait_for_loading_to_finish(replies_loading)
                        self._selenium.wait_for_element_intractable(replies_messages_path)
                        replies_messages_list = self._selenium.get_text_list(replies_messages_path)
                        messages_data.extend(replies_messages_list)
                        self._selenium.click_element(replies_section_close_button)
                        time.sleep(0.5)
                        replies_id.append(replies_messages[i].id)

            if messages_data:
                current_last = messages_data[-1]
                if current_last == last_message:
                    same_count += 1
                    print(f"⚠️ Same last message detected ({same_count}/{max_same})")
                    time.sleep(1)
                else:
                    same_count = 0
                    print("✅ New message found, reset same_count")
                last_message = current_last

            if same_count >= max_same:
                print("🛑 Stopping: Reached latest message, no more new messages.")
                break

        return list(dict.fromkeys([o.strip() for o in messages_data if o not in ""]))

    def community_groups_channel_id(self, community_name):
        return self.communities[community_name]["channels"]

    def jump_to_jan_2025(self, channel_id, channel_url):
        date_selection_dropdown = '(//button[@aria-haspopup="menu" and @aria-label="Jump to date"])[last()]'
        jump_to_specific_path = '//button[@data-qa="menu_item_button"]/div[.="Jump to a specific date"]'
        previous_month_button = '//button[@data-qa="cal_header_previous_month_btn"]'
        january_month_path = "//span[.='January 2025']"
        first_jan_path = '//button[@data-qa-date="2025-01-01"]'
        new_messages_path = '//button[@aria-label="Mark as read (esc)"]'
        loading_path = '//div[@class="c-message_list__spinner"]'
        message_input = '//div[@data-qa="message_input"]'

        self._selenium.go_to_url(channel_url)
        self._selenium.wait_for_element_intractable(message_input)

        if self._selenium.isElementPresent(new_messages_path):
            self._selenium.click_element(new_messages_path)
            time.sleep(0.5)

        self._selenium.click_element(date_selection_dropdown)
        time.sleep(1)
        self._selenium.click_element(jump_to_specific_path)
        time.sleep(1)

        while self._selenium.isElementPresent(january_month_path) is False:
            self._selenium.click_element(previous_month_button)
        self._selenium.click_element(first_jan_path)
        self._selenium.wait_for_loading_to_finish(loading_path)
        time.sleep(1)

    def navigate_to_slack(self):
        self._selenium.go_to_url('https://app.slack.com/client')
        input("After login press enter to continue...")

SlackScraper()