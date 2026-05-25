"""
category_permissions.py — Modmail Plugin
=========================================
Automatically sets channel permissions when a thread is created,
based on which category it lands in.

SETUP INSTRUCTIONS:
  1. Fill in your real Role IDs and Category IDs below (CONFIGURATION section).
  2. Upload this file to a public GitHub repo, e.g.:
       YourUsername/modmail-plugins/category_permissions/category_permissions.py
  3. Load it in Discord:
       ?plugin load YourUsername/modmail-plugins
  4. Make sure your Modmail bot has "Manage Channels" permission.

HOW TO GET IDs:
  - Enable Developer Mode in Discord (Settings → Advanced → Developer Mode)
  - Right-click a role or channel/category → "Copy ID"
"""

import discord
from discord.ext import commands


# ============================================================
#  CONFIGURATION — Replace every 0 with your real Discord IDs
# ============================================================

# --- Roles that can TALK in ALL categories (overrides everything) ---
GLOBAL_TALK_ROLES = {
    "SCE":  1245041703212154922,   # @SCE | Southern Cross Executive      — REPLACE WITH REAL ID
    "NSD":  1105155764156379176,   # @NSD | National Strategy Director    — REPLACE WITH REAL ID
}

# --- Category-specific role access ---
# Format: "Category Name": { "ROLE_SHORTNAME": ROLE_ID, ... }
#
# Every role listed here gets:  view_channel=True, send_messages=True
# @everyone always gets:        view_channel=False  (hidden from everyone else)
#
# Global talk roles above are added on top automatically.

CATEGORY_ROLES = {
    # ── Partnership Tickets ──────────────────────────────────
    "Partnership Tickets": {
        "CRM": 1209162288016265268,   # @CRM | Commonwealth Relations Manager  — REPLACE
        "CRT": 1505548432788689057,   # @CRT | Commonwealth Relations Team     — REPLACE
    },

    # ── General Enquiries ────────────────────────────────────
    "General Enquiries": {
        "CAO": 1507919951296467122,   # @CAO | Coast Operations Manager        — REPLACE
        "COT": 1505548409287741571,   # @COT | Coast Operations Team           — REPLACE
    },

    # ── Resell Enquiries ─────────────────────────────────────
    "Resell Enquiries": {
        "TOEO": 1046072327055622302,  # @TOEO | Tasman Operations Exec Officers — REPLACE
    },

    # ── Staff Applications ───────────────────────────────────
    # No extra viewer roles — only global talk roles can see these.
    "Staff Applications": {},
}

# ============================================================
#  END OF CONFIGURATION
# ============================================================


class CategoryPermissions(commands.Cog):
    """Sets per-category channel permissions when a Modmail thread is created."""

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_thread_create(self, thread):
        """Fires whenever Modmail opens a new thread channel."""
        channel = thread.channel
        category = channel.category

        if category is None:
            return  # Thread has no category — nothing to do

        category_name = category.name

        # Find matching config entry (case-insensitive)
        matched_key = None
        for key in CATEGORY_ROLES:
            if key.lower() == category_name.lower():
                matched_key = key
                break

        if matched_key is None:
            return  # Category not in our config — leave permissions alone

        guild = channel.guild
        overwrites = {}

        # 1. Hide from @everyone
        overwrites[guild.default_role] = discord.PermissionOverwrite(
            view_channel=False
        )

        # 2. Add category-specific roles (view + send)
        for short_name, role_id in CATEGORY_ROLES[matched_key].items():
            role = guild.get_role(role_id)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                )
            else:
                print(
                    f"[CategoryPermissions] WARNING: Role '{short_name}' "
                    f"(ID {role_id}) not found in guild."
                )

        # 3. Add global talk roles (view + send) — always applied
        for short_name, role_id in GLOBAL_TALK_ROLES.items():
            role = guild.get_role(role_id)
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True,
                )
            else:
                print(
                    f"[CategoryPermissions] WARNING: Global role '{short_name}' "
                    f"(ID {role_id}) not found in guild."
                )

        # 4. Apply all overwrites to the thread channel
        try:
            await channel.edit(overwrites=overwrites)
            print(
                f"[CategoryPermissions] Applied permissions for "
                f"'{category_name}' → #{channel.name}"
            )
        except discord.Forbidden:
            print(
                "[CategoryPermissions] ERROR: Bot lacks 'Manage Channels' permission."
            )
        except discord.HTTPException as e:
            print(f"[CategoryPermissions] ERROR applying permissions: {e}")


async def setup(bot):
    await bot.add_cog(CategoryPermissions(bot))
